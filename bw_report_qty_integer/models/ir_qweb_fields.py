# Copyright 2026 BWEALTHICS LLC
# Part of bw_report_qty_integer. License LGPL-3.
from odoo import api, models
from odoo.tools import float_utils

# Nombre de la precisión decimal de cantidades en Odoo 18 (módulo product,
# product/data/product_data.xml). En Odoo 19 pasó a "Product Unit".
QTY_PRECISION = "Product Unit of Measure"


class IrQwebFieldFloat(models.AbstractModel):
    _inherit = "ir.qweb.field.float"

    @api.model
    def record_to_html(self, record, field_name, options):
        # Core convierte digits="Product Unit of Measure" en un entero
        # (precision=2) antes de llamar a value_to_html, y el nombre se
        # pierde (base/models/ir_qweb_fields.py, record_to_html). Se marca
        # aquí.
        field = record._fields[field_name]
        if getattr(field, "_digits", None) == QTY_PRECISION:
            options = dict(options, bw_qty_integer=True)
        return super().record_to_html(record, field_name, options)

    @api.model
    def value_to_html(self, value, options):
        precision = self._bw_qty_precision(options)
        if precision is not None:
            rounded = float_utils.float_round(
                value, precision_digits=precision)
            if rounded == int(rounded):
                options = dict(options, precision=0, min_precision=None)
                options.pop("decimal_precision", None)
                # + 0.0 evita imprimir "-0" cuando el redondeo da -0.0
                value = rounded + 0.0
        return super().value_to_html(value, options)

    @api.model
    def _bw_qty_precision(self, options):
        """Precisión de cantidad aplicable, o None si no es cantidad."""
        if options.get("decimal_precision") == QTY_PRECISION:
            return self.env["decimal.precision"].precision_get(QTY_PRECISION)
        if options.get("bw_qty_integer") and \
                options.get("precision") is not None:
            return options["precision"]
        return None
