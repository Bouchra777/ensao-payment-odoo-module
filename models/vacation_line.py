from odoo import api, fields, models

class EnsaoVacationLine(models.Model):
    _name = "ensao.vacation.line"
    _description = "Vacation Line"
    _order = "id desc"

    request_id = fields.Many2one("ensao.payment.request", required=True, ondelete="cascade")
    description = fields.Char(string="Description", required=True)

    vacation_type = fields.Selection(
        [("td", "TD"), ("tp", "TP"), ("cours", "Cours"), ("autre", "Autre")],
        string="Type",
        required=True,
        default="td",
    )

    quantity = fields.Float(string="Hours", default=1.0, required=True)
    unit_price = fields.Monetary(string="Hourly Rate", default=0.0, required=True)

    currency_id = fields.Many2one(related="request_id.currency_id", store=True, readonly=True)

    total_line = fields.Monetary(string="Total", compute="_compute_total_line", store=True)

    @api.depends("quantity", "unit_price")
    def _compute_total_line(self):
        for rec in self:
            rec.total_line = (rec.quantity or 0.0) * (rec.unit_price or 0.0)
