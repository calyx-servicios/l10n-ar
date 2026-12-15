{
    "name": "Calyx - Filtros Activo / Pasivo en diferencia de cambio",
    "summary": "Filtra por cuentas de Activo o de Pasivo el reporte de ganancias "
    "y pérdidas no realizadas por diferencia de cambio y su asiento de ajuste",
    # Odoo interpreta el README como RST: la descripción evita que la tabla
    # Markdown del README.md genere errores en la ficha del módulo.
    "description": "Activa los filtros guardados en el reporte de ganancias y "
    "pérdidas no realizadas y agrega los filtros compartidos «Activo» y "
    "«Pasivo». Ver README.md.",
    "version": "19.0.1.0.0",
    "category": "Accounting/Accounting",
    "author": "Calyx Servicios S.A.",
    "website": "https://www.calyxservicios.com.ar",
    "license": "LGPL-3",
    "depends": ["account_reports"],
    "data": [
        "data/account_report_data.xml",
        "data/ir_filters_data.xml",
    ],
    "installable": True,
    "application": False,
}
