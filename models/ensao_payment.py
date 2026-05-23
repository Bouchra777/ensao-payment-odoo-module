from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EnsaoPayment(models.Model):
    _name = "ensao.payment"
    _description = "ENSAO Payment"
    _inherit = ["mail.thread"]
    _order = "payment_date desc, id desc"

    name = fields.Char(
        string="Payment Ref",
        required=True,
        copy=False,
        default="New",
        tracking=True
    )

    request_id = fields.Many2one(
        "ensao.payment.request",
        string="Payment Request",
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
    )

    payment_date = fields.Date(
        string="Payment Date",
        default=fields.Date.context_today,
        required=True,
        tracking=True
    )

    amount = fields.Monetary(string="Amount Paid", required=True, tracking=True)

    currency_id = fields.Many2one(
        "res.currency",
        related="request_id.currency_id",
        store=True,
        readonly=True
    )

    payment_method = fields.Selection(
        [
            ("bank", "Bank Transfer"),
            ("cash", "Cash"),
            ("check", "Check"),
            ("other", "Other"),
        ],
        string="Payment Method",
        default="bank",
        required=True,
        tracking=True,
    )

    transaction_ref = fields.Char(string="Transaction / Receipt Ref", tracking=True)
    note = fields.Text(string="Notes")

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("posted", "Posted"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        tracking=True,
        required=True,
    )

    # -------------------------
    # Create / Write / Delete
    # -------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("state") == "posted":
                raise UserError(_("You cannot create a Payment directly in Posted state."))

            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("ensao.payment") or "New"

        records = super().create(vals_list)

        for rec in records:
            rec._check_business_rules()
            rec.message_post(body=_("Payment created."))

        return records

    def write(self, vals):
        res = super().write(vals)
        for rec in self:
            rec._check_business_rules()
        return res

    def unlink(self):
        for rec in self:
            if rec.state == "posted":
                raise UserError(_("You cannot delete a Posted payment."))
        return super().unlink()

    # -------------------------
    # Business Rules
    # -------------------------
    def _check_business_rules(self):
        """
        Rules:
        1) Amount must be > 0
        2) Amount <= request total_amount
        3) Only ONE posted payment per request
        """
        for rec in self:
            if not rec.request_id:
                continue

            if rec.amount <= 0:
                raise UserError(_("Amount Paid must be greater than 0."))

            if rec.amount > rec.request_id.total_amount:
                raise UserError(
                    _("Amount Paid (%s) cannot exceed Request Total (%s).")
                    % (rec.amount, rec.request_id.total_amount)
                )

            if rec.state == "posted":
                posted_count = self.search_count([
                    ("request_id", "=", rec.request_id.id),
                    ("state", "=", "posted"),
                    ("id", "!=", rec.id),
                ])
                if posted_count > 0:
                    raise UserError(_("This Payment Request already has a Posted payment."))

    # -------------------------
    # Workflow Actions
    # -------------------------
    def action_post(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft payments can be posted."))

            if rec.request_id.state != "finance_approved":
                raise UserError(_("You can only post a payment when the request is Finance Approved."))

            rec._check_business_rules()

            rec.state = "posted"
            rec.message_post(body=_("Payment posted."))

            # Sync request state
            rec.request_id.state = "paid"
            rec.request_id.message_post(body=_("Request marked as Paid (payment posted)."))

    def action_cancel(self):
        for rec in self:
            if rec.state == "posted":
                raise UserError(_("You cannot cancel a Posted payment."))
            rec.state = "cancelled"
            rec.message_post(body=_("Payment cancelled."))

    def action_reset_to_draft(self):
        for rec in self:
            if rec.state != "cancelled":
                raise UserError(_("Only Cancelled payments can be reset to Draft."))
            rec.state = "draft"
            rec.message_post(body=_("Payment reset to Draft."))
