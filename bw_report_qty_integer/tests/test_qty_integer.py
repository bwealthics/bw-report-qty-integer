# Copyright 2026 BWEALTHICS LLC
# Part of bw_report_qty_integer. License LGPL-3.
from odoo.tests import TransactionCase, tagged

from ..models.ir_qweb_fields import QTY_PRECISION


@tagged("post_install", "-at_install")
class TestQtyInteger(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, lang="en_US"))
        cls.converter = cls.env["ir.qweb.field.float"]
        cls.env["decimal.precision"].search(
            [("name", "=", QTY_PRECISION)]).digits = 2

    def _value(self, value, **options):
        options.setdefault("decimal_precision", QTY_PRECISION)
        return self.converter.value_to_html(value, options)

    def test_integer_without_decimals(self):
        self.assertEqual(self._value(5.0), "5")
        self.assertEqual(self._value(1.0), "1")
        self.assertEqual(self._value(0.0), "0")
        self.assertEqual(self._value(1000.0), "1,000")

    def test_fraction_keeps_precision(self):
        self.assertEqual(self._value(2.5), "2.50")
        self.assertEqual(self._value(1.25), "1.25")

    def test_rounds_before_deciding(self):
        self.assertEqual(self._value(4.9996), "5")
        self.assertEqual(self._value(-0.001), "0")

    def test_negative_integer(self):
        self.assertIn("5", self._value(-5.0))
        self.assertNotIn(".", self._value(-5.0))

    def test_other_precisions_untouched(self):
        self.assertEqual(
            self.converter.value_to_html(5.0, {"precision": 2}), "5.00")
        self.assertEqual(
            self.converter.value_to_html(
                5.0, {"decimal_precision": "Discount"}), "5.00")

    def test_field_with_qty_digits(self):
        partner = self.env["res.partner"].create({"name": "Proveedor"})
        product = self.env["product.product"].create({"name": "Pieza"})
        supplierinfo = self.env["product.supplierinfo"].create({
            "partner_id": partner.id,
            "product_tmpl_id": product.product_tmpl_id.id,
            "min_qty": 3.0,
            "price": 5.0,
        })
        self.assertEqual(
            self.converter.record_to_html(supplierinfo, "min_qty", {}), "3")
        supplierinfo.min_qty = 3.5
        self.assertEqual(
            self.converter.record_to_html(supplierinfo, "min_qty", {}),
            "3.50")
        # price no usa la precisión de cantidad: no cambia
        self.assertNotEqual(
            self.converter.record_to_html(supplierinfo, "price", {}), "5")

    def test_sale_order_report(self):
        if "sale.order" not in self.env:
            self.skipTest("sale no está instalado")
        partner = self.env["res.partner"].create({"name": "Cliente"})
        product = self.env["product.product"].create({
            "name": "Pieza", "list_price": 3.0, "taxes_id": False})
        order = self.env["sale.order"].create({
            "partner_id": partner.id,
            "order_line": [
                (0, 0, {"product_id": product.id, "product_uom_qty": 7.0}),
                (0, 0, {"product_id": product.id, "product_uom_qty": 2.5}),
            ],
        })
        html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "sale.report_saleorder", order.ids)
        html = html.decode()
        # 7 x 3.00 = 21.00 y 2.5 x 3.00 = 7.50: ningún importe es "7"
        self.assertRegex(html, r">\s*7\s*<")
        self.assertNotIn("7.00", html)
        self.assertIn("2.50", html)

    def test_purchase_order_report(self):
        if "purchase.order" not in self.env:
            self.skipTest("purchase no está instalado")
        partner = self.env["res.partner"].create({"name": "Proveedor"})
        product = self.env["product.product"].create({
            "name": "Pieza", "supplier_taxes_id": False})
        order = self.env["purchase.order"].create({
            "partner_id": partner.id,
            "order_line": [
                (0, 0, {"product_id": product.id, "product_qty": 7.0,
                        "price_unit": 3.0, "taxes_id": False}),
                (0, 0, {"product_id": product.id, "product_qty": 2.5,
                        "price_unit": 3.0, "taxes_id": False}),
            ],
        })
        html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "purchase.report_purchaseorder", order.ids)
        html = html.decode()
        self.assertRegex(html, r">\s*7\s*<")
        self.assertNotIn("7.00", html)
        self.assertIn("2.50", html)

    def test_delivery_slip_report(self):
        # En Odoo 18 el albarán imprime move.product_uom_qty con t-field
        # (stock/report/report_deliveryslip.xml); en 19 ya usa format_number.
        if "stock.picking" not in self.env:
            self.skipTest("stock no está instalado")
        partner = self.env["res.partner"].create({"name": "Cliente"})
        product = self.env["product.product"].create({
            "name": "Pieza", "is_storable": True})
        picking_type = self.env.ref("stock.picking_type_out")
        picking = self.env["stock.picking"].create({
            "partner_id": partner.id,
            "picking_type_id": picking_type.id,
            "location_id": picking_type.default_location_src_id.id,
            "location_dest_id": self.env.ref(
                "stock.stock_location_customers").id,
            "move_ids": [
                (0, 0, {"name": "Pieza", "product_id": product.id,
                        "product_uom_qty": 7.0,
                        "product_uom": product.uom_id.id}),
                (0, 0, {"name": "Pieza", "product_id": product.id,
                        "product_uom_qty": 2.5,
                        "product_uom": product.uom_id.id}),
            ],
        })
        html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "stock.report_deliveryslip", picking.ids)
        html = html.decode()
        self.assertRegex(html, r">\s*7\s*<")
        self.assertNotIn("7.00", html)
        self.assertIn("2.50", html)
