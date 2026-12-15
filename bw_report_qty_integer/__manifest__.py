# Copyright 2026 BWEALTHICS LLC
# Part of bw_report_qty_integer. License LGPL-3.
{
    "name": "Cantidades enteras sin decimales en documentos",
    "summary": "Imprime 5 en vez de 5.00 en cantidades de unidad de medida",
    "description": """
En los documentos QWeb (orden de venta, orden de compra, recepción y
despacho, y cualquier otro), una cantidad con la precisión decimal de
unidad de medida que sea entera se imprime sin decimales: 5 en vez de
5.00. Las cantidades fraccionarias conservan la precisión configurada
(2.50 sigue siendo 2.50).

Actúa en el conversor ``ir.qweb.field.float``, sin tocar plantillas.
""",
    "version": "18.0.1.0.0",
    "license": "LGPL-3",
    "author": "BWEALTHICS LLC",
    "website": "https://www.bwealthics.com",
    "category": "Technical",
    "depends": ["product"],
    "data": [],
    "installable": True,
}
