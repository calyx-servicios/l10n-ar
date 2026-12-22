import logging

from werkzeug.exceptions import Forbidden

from odoo.http import request, route

from odoo.addons.l10n_ar_ux.controllers.portal import L10nArCustomerPortal

_logger = logging.getLogger(__name__)


class CalyxL10nArCustomerPortal(L10nArCustomerPortal):
    def _get_optional_fields(self):
        """La empresa del contacto la define el backend: no se guarda desde el formulario."""
        return [field for field in super()._get_optional_fields() if field != "commercial_partner_id"]

    @route()
    def account(self, redirect=None, **post):
        """Rechaza el formulario si trae una empresa distinta de la del usuario.

        La plantilla de l10n_ar_ux envía ``commercial_partner_id`` en un campo oculto. Se quita
        siempre de ``post`` (Odoo marcaría como desconocido un campo fuera de sus listas) y, si
        no coincide con la empresa del usuario, se corta antes de escribir nada.
        """
        received = post.pop("commercial_partner_id", None)
        if received is not None and request.httprequest.method == "POST":
            user = request.env.user
            own_id = user.partner_id.commercial_partner_id.id
            try:
                matches = int(received) == own_id
            except (TypeError, ValueError):
                matches = False
            if not matches:
                _logger.warning(
                    "Mi cuenta: el usuario %s envió la empresa %r en lugar de la propia (%s). Pedido rechazado.",
                    user.id,
                    received,
                    own_id,
                )
                raise Forbidden()
        return super().account(redirect=redirect, **post)
