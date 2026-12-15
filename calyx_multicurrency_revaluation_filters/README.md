# Calyx - Filtros Activo / Pasivo en diferencia de cambio

Permite ver el reporte **Ganancias/pérdidas de moneda no realizadas** (*Unrealized Currency
Gains/Losses*, `account_reports.multicurrency_revaluation_report`) y generar su asiento de ajuste
solo para las cuentas de **Activo** o solo para las de **Pasivo**.

Tarea de origen: ODOO_CU-2645 (EG Impresores).

## Qué hace

Empaqueta configuración estándar de Odoo 19 Enterprise, sin código Python:

- Activa los filtros guardados (`filter_aml_ir_filters`) en el reporte estándar. Extiende
  el registro estándar en vez de duplicarlo, porque el asistente del asiento de ajuste lo
  busca por su xmlid.
- Crea dos filtros guardados sobre `account.move.line`, compartidos con todos los
  usuarios (sin usuarios asignados):

| Filtro | Dominio | Tipos de cuenta que entran hoy |
|---|---|---|
| Activo | `[('account_id.internal_group', 'in', ['asset'])]` | `asset_receivable`, `asset_cash`, `asset_current`, `asset_non_current`, `asset_prepayments`, `asset_fixed` |
| Pasivo | `[('account_id.internal_group', 'in', ['liability'])]` | `liability_payable`, `liability_credit_card`, `liability_current`, `liability_non_current` |

`internal_group` se busca como `account_type LIKE 'asset%'` / `'liability%'`. Si Odoo
agrega un tipo de cuenta nuevo de esos grupos, entra solo. La búsqueda de ese campo solo
admite el operador `in`.

## Cómo se usa

En el reporte **Ganancias/pérdidas de moneda no realizadas**, menú **Filtros**, marcá
«Activo» o «Pasivo».

- Los totales, el PDF y el XLSX salen filtrados.
- El botón **Asiento de ajuste** abre el asistente con las opciones del reporte: la vista
  previa y el asiento incluyen solo las cuentas filtradas, más sus contrapartidas de
  provisión.
- Con los dos filtros marcados se combinan con OR y aparecen ambos grupos.
- Si se ajusta Activo y después Pasivo quedan dos asientos, cada uno con su reversión.
- Sin filtros, el resultado es el del reporte estándar.

El universo de cuentas sigue siendo el del estándar: cuentas que no son de resultado ni
de orden y tienen moneda secundaria, o cuentas a cobrar/pagar con apuntes en otra moneda.

## A tener en cuenta

- El reporte lista **todos** los filtros guardados de Apuntes contables que el usuario
  puede ver. Si alguien guarda un favorito compartido en Apuntes contables, también
  aparece acá. Los usuarios con «Ajustes» (`base.group_erp_manager`) ven además los
  favoritos privados de otros usuarios.
- El tilde del reporte se conserva al actualizar `account_reports`: su XML no define ese
  campo, y su cálculo solo se dispara si cambia el reporte raíz o la sección
  (`account/models/account_report.py:189-216`), que este reporte no tiene.

## Desinstalación

Desinstalar el módulo borra los dos filtros. El tilde `filter_aml_ir_filters` queda
activo en el reporte; sin filtros guardados de apuntes no muestra nada. Para quitarlo,
destildá «Filtros favoritos» en la configuración del reporte (modo desarrollador).
