from odoo import http
from odoo.tests import HttpCase, new_test_user, tagged

CONTROLLER_LOGGER = "odoo.addons.calyx_l10n_ar_portal_security.controllers.portal"


@tagged("post_install", "-at_install")
class TestPortalAccount(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.cuit = cls.env.ref("l10n_ar.it_cuit")
        cls.iva_ri = cls.env.ref("l10n_ar.res_IVARI")
        cls.country_ar = cls.env.ref("base.ar")
        cls.user_a = cls._create_portal_user("portal_ar_a", "Farmacia de prueba A", "30711111111")
        cls.user_b = cls._create_portal_user("portal_ar_b", "Farmacia de prueba B", "30722222225")
        cls.partner_a = cls.user_a.partner_id
        cls.partner_b = cls.user_b.partner_id

    @classmethod
    def _create_portal_user(cls, login, name, vat):
        user = new_test_user(cls.env, login=login, password=login, groups="base.group_portal", name=name)
        user.partner_id.write(
            {
                "is_company": True,
                "email": f"{login}@example.com",
                "phone": "1140000000",
                "street": "Av. de Prueba 123",
                "city": "CABA",
                "country_id": cls.country_ar.id,
                "l10n_latam_identification_type_id": cls.cuit.id,
                "vat": vat,
                "l10n_ar_afip_responsibility_type_id": cls.iva_ri.id,
            }
        )
        return user

    def _account_form(self, partner, **overrides):
        """Datos que envía el formulario de «Mi cuenta» para ``partner``."""
        data = {
            "name": partner.name,
            "email": partner.email,
            "phone": partner.phone,
            "street": partner.street,
            "city": partner.city,
            "country_id": str(partner.country_id.id),
            "l10n_latam_identification_type_id": str(self.cuit.id),
            "vat": partner.vat,
            "l10n_ar_afip_responsibility_type_id": str(self.iva_ri.id),
            "commercial_partner_id": str(partner.commercial_partner_id.id),
            "csrf_token": http.Request.csrf_token(self),
        }
        data.update(overrides)
        return data

    def test_own_data_update(self):
        """Un usuario de portal puede cambiar los datos de su propia empresa."""
        self.authenticate(self.user_a.login, self.user_a.login)
        response = self.url_open("/my/account", data=self._account_form(self.partner_a, vat="30733333339"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.url.endswith("/my/home"), "El formulario tendría que guardar y volver al inicio")
        self.env.invalidate_all()
        self.assertEqual(self.partner_a.vat, "30733333339")
        self.assertEqual(self.partner_a.commercial_partner_id, self.partner_a)

    def test_other_commercial_partner_rejected(self):
        """Si el formulario trae otra empresa, se rechaza sin escribir nada."""
        self.authenticate(self.user_a.login, self.user_a.login)
        data = self._account_form(self.partner_a, vat="30744444442", commercial_partner_id=str(self.partner_b.id))
        with self.assertLogs(CONTROLLER_LOGGER, "WARNING"):
            response = self.url_open("/my/account", data=data)
        self.assertEqual(response.status_code, 403)
        self.env.invalidate_all()
        self.assertEqual(self.partner_b.vat, "30722222225", "La otra empresa no tiene que cambiar")
        self.assertEqual(self.partner_a.vat, "30711111111", "Un pedido rechazado no escribe nada")
        self.assertEqual(self.partner_a.commercial_partner_id, self.partner_a, "La cuenta no se vincula a otra empresa")

    def test_try_write_commercial_ignores_received_partner(self):
        """El método del modelo escribe en la empresa del usuario, aunque reciba otra."""
        error, messages = (
            self.env["res.partner"]
            .with_user(self.user_a)
            .try_write_commercial(
                {
                    "vat": "30744444442",
                    "l10n_latam_identification_type_id": str(self.cuit.id),
                    "l10n_ar_afip_responsibility_type_id": str(self.iva_ri.id),
                    "commercial_partner_id": str(self.partner_b.id),
                }
            )
        )
        self.assertFalse(error, messages)
        self.env.invalidate_all()
        self.assertEqual(self.partner_b.vat, "30722222225")
        self.assertEqual(self.partner_a.vat, "30744444442")

    def test_rpc_cannot_write_other_partner(self):
        """La llamada directa por RPC tampoco puede escribir en otra empresa."""
        self.authenticate(self.user_a.login, self.user_a.login)
        self.make_jsonrpc_request(
            "/web/dataset/call_kw/res.partner/try_write_commercial",
            {
                "model": "res.partner",
                "method": "try_write_commercial",
                "args": [
                    {
                        "vat": "30744444442",
                        "l10n_latam_identification_type_id": str(self.cuit.id),
                        "l10n_ar_afip_responsibility_type_id": str(self.iva_ri.id),
                        "commercial_partner_id": str(self.partner_b.id),
                    }
                ],
                "kwargs": {},
            },
        )
        self.env.invalidate_all()
        self.assertEqual(self.partner_b.vat, "30722222225")

    def test_portal_reads_only_own_notifications(self):
        """Un usuario de portal lee sus avisos internos, no los de otros."""
        message_a = self.partner_a.message_post(
            body="Aviso para A", partner_ids=self.partner_a.ids, message_type="comment", subtype_xmlid="mail.mt_comment"
        )
        message_b = self.partner_b.message_post(
            body="Aviso para B", partner_ids=self.partner_b.ids, message_type="comment", subtype_xmlid="mail.mt_comment"
        )
        own = message_a.sudo().notification_ids
        other = message_b.sudo().notification_ids
        self.assertTrue(own and other, "Los mensajes de prueba tendrían que generar avisos")

        visible = self.env["mail.notification"].with_user(self.user_a).search([])
        self.assertTrue(set(own.ids) <= set(visible.ids), "El usuario tiene que seguir viendo sus avisos")
        self.assertFalse(set(other.ids) & set(visible.ids), "El usuario no tiene que ver avisos de otros")
