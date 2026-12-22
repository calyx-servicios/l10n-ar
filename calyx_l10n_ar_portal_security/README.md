# Seguridad del portal: datos fiscales y avisos propios

Ajusta permisos del portal en Odoo 17 con la localización argentina de ADHOC (`l10n_ar_ux`):

- desde «Mi cuenta» (`/my/account`), un usuario de portal solo modifica los datos fiscales de su
  propia empresa: CUIT, tipo de documento y responsabilidad AFIP;
- un usuario de portal solo lee sus propios avisos internos (`mail.notification`).

## Qué hace

- **Formulario de «Mi cuenta».** La plantilla de `l10n_ar_ux` envía la empresa del contacto
  (`commercial_partner_id`) en un campo oculto. El módulo la quita del pedido y, si no coincide
  con la empresa del usuario que ingresó, rechaza el pedido (403) sin escribir nada y deja un
  aviso en el log. La empresa del contacto tampoco se guarda como dato del formulario.
- **Método `try_write_commercial`.** Escribe los datos fiscales siempre en la empresa del
  usuario actual, sin importar la que reciba. Cubre también las llamadas directas por RPC.
- **Avisos internos.** Agrega para portal la regla de lectura de `mail.notification` que Odoo
  incorporó en junio de 2025 (`mail.ir_rule_mail_notifications_group_portal`): el usuario ve los
  avisos de los que es destinatario o autor. Las bases que no actualizaron `mail` desde entonces
  no la tienen y el portal puede leer todos los avisos. Si la regla de Odoo ya existe, la del
  módulo no cambia nada.

No cambia la pantalla: el usuario ve y usa el portal igual que antes.

## Configuración

No requiere configuración. Se instala sobre una base que ya tenga `l10n_ar_ux`.

## Contexto

En las ramas 18.0 y 19.0 de `ingadhoc/odoo-argentina` el método ya usa la empresa del usuario
(commit `45f7769e`). La rama 17.0 sigue tomando la que envía el navegador.
