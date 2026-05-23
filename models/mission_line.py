from odoo import api, fields, models

class EnsaoMissionLine(models.Model):
    _name = "ensao.mission.line"
    _description = "Mission Expense Line"

    request_id = fields.Many2one(
        "ensao.payment.request",
        string="Payment Request",
        required=True,
        ondelete="cascade"
    )

    description = fields.Char(string="Description", required=True)

    quantity = fields.Float(string="Qty", default=1.0, required=True)
    unit_price = fields.Monetary(string="Unit Price", default=0.0, required=True)

    currency_id = fields.Many2one(
        related="request_id.currency_id",
        store=True,
        readonly=True
    )

    total_line = fields.Monetary(
        string="Line Total",
        compute="_compute_total_line",
        store=True
    )

    @api.depends("quantity", "unit_price")
    def _compute_total_line(self):
        for rec in self:
            rec.total_line = (rec.quantity or 0.0) * (rec.unit_price or 0.0)
