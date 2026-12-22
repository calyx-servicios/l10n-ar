from odoo import api, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    @api.model
    def try_write_commercial(self, data):
        """Escribe los datos fiscales solo en la empresa del usuario que ingresó.

        l10n_ar_ux toma la empresa de ``data["commercial_partner_id"]``, un valor que llega del
        navegador, y la escribe con sudo. El método es público, así que también se puede llamar
        por RPC. Acá se usa siempre la empresa del usuario actual, sin importar el valor recibido.
        """
        user = self.env.user
        if user._is_public():
            return {}, []
        data = dict(data, commercial_partner_id=user.partner_id.commercial_partner_id.id)
        return super().try_write_commercial(data)
