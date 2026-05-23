from odoo import api, fields, models, _
from odoo.exceptions import UserError, AccessError


class EnsaoPaymentRequest(models.Model):
    _name = "ensao.payment.request"
    _description = "ENSAO Payment Request"
    _inherit = ["mail.thread"]
    _order = "create_date desc"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        default="New",
        tracking=True
    )

    request_type = fields.Selection(
        [("mission", "Déplacement (Mission)"), ("vacation", "Vacation")],
        string="Type",
        required=True,
        default="mission",
        tracking=True,
    )

    requester_id = fields.Many2one(
        "res.partner",
        string="Demandeur",
        default=lambda self: self.env.user.partner_id,
        required=True,
        tracking=True,
        readonly=True,   # UI lock
    )

    date_request = fields.Date(
        string="Date",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("manager_approved", "Manager Approved"),
            ("finance_approved", "Finance Approved"),
            ("paid", "Paid"),
            ("rejected", "Rejected"),
        ],
        default="draft",
        tracking=True,
        required=True,
    )

    mission_line_ids = fields.One2many(
        "ensao.mission.line", "request_id", string="Mission Lines"
    )
    vacation_line_ids = fields.One2many(
        "ensao.vacation.line", "request_id", string="Vacation Lines"
    )

    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id,
        required=True
    )

    total_amount = fields.Monetary(
        string="Total",
        compute="_compute_total",
        store=True,
        tracking=True
    )

    # ✅ Link to the auto-created payment
    payment_id = fields.Many2one(
        "ensao.payment",
        string="Payment",
        readonly=True,
        copy=False,
        tracking=True,
    )

    # -------------------------
    # Helpers (Security)
    # -------------------------
    def _is_manager(self):
        return self.user_has_groups("ensao_payment.group_ensao_payment_manager")

    def _is_finance(self):
        return self.user_has_groups("ensao_payment.group_ensao_payment_finance")

    # -------------------------
    # ORM Overrides
    # -------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Force requester to current user's partner
            vals["requester_id"] = self.env.user.partner_id.id

            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("ensao.payment.request") or "New"

        records = super().create(vals_list)

        for rec in records:
            rec.message_post(body=_("Payment request created."))

        return records

    def write(self, vals):
        # block changing requester
        if "requester_id" in vals:
            raise UserError(_("You cannot change the requester. It is filled automatically."))

        for rec in self:
            if rec.state != "draft":
                allowed = {
                    "state",
                    "message_follower_ids",
                    "message_ids",
                    "activity_ids",
                    "activity_state",
                    "activity_user_id",
                    "activity_type_id",
                    "activity_date_deadline",
                    "message_main_attachment_id",
                    "payment_id",  # allow system linking the payment
                }
                forbidden = set(vals.keys()) - allowed
                if forbidden:
                    raise UserError(_("You cannot modify this request once it is submitted."))

        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("You can only delete a Draft request."))
        return super().unlink()

    # -------------------------
    # Compute
    # -------------------------
    @api.depends("request_type", "mission_line_ids.total_line", "vacation_line_ids.total_line")
    def _compute_total(self):
        for rec in self:
            if rec.request_type == "mission":
                rec.total_amount = sum(rec.mission_line_ids.mapped("total_line"))
            else:
                rec.total_amount = sum(rec.vacation_line_ids.mapped("total_line"))

    # -------------------------
    # Workflow Actions
    # -------------------------
    def action_submit(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft requests can be submitted."))

            if rec.request_type == "mission" and not rec.mission_line_ids:
                raise UserError(_("Add at least one Mission line."))
            if rec.request_type == "vacation" and not rec.vacation_line_ids:
                raise UserError(_("Add at least one Vacation line."))

            rec.state = "submitted"
            rec.message_post(body=_("Request submitted."))

    def action_manager_approve(self):
        for rec in self:
            if not rec._is_manager():
                raise AccessError(_("Only a Manager can approve at this step."))
            if rec.state != "submitted":
                raise UserError(_("Request must be in Submitted state."))

            rec.state = "manager_approved"
            rec.message_post(body=_("Manager approved the request."))

    def action_finance_approve(self):
        for rec in self:
            if not rec._is_finance():
                raise AccessError(_("Only Finance can approve at this step."))
            if rec.state != "manager_approved":
                raise UserError(_("Request must be Manager Approved."))

            # 1) finance approve
            rec.state = "finance_approved"
            rec.message_post(body=_("Finance approved the request."))

            # 2) AUTO create payment (draft) if not already created
            if not rec.payment_id:
                payment_vals = {
                    "request_id": rec.id,
                    "payment_date": fields.Date.context_today(self),
                    "payment_method": "bank",
                    "transaction_ref": rec.name,
                    "amount": rec.total_amount,
                    "state": "draft",
                }
                payment = self.env["ensao.payment"].create(payment_vals)
                rec.payment_id = payment.id
                rec.message_post(body=_("Payment created automatically: %s") % payment.name)

    def action_reject(self):
        for rec in self:
            if not (rec._is_manager() or rec._is_finance()):
                raise AccessError(_("Only Manager/Finance can reject a request."))
            if rec.state in ("paid", "rejected"):
                raise UserError(_("You cannot reject a Paid/Rejected request."))

            rec.state = "rejected"
            rec.message_post(body=_("Request rejected."))

    def action_reset_to_draft(self):
        for rec in self:
            if not (rec._is_manager() or rec._is_finance()):
                raise AccessError(_("Only Manager/Finance can reset to Draft."))
            rec.state = "draft"
            rec.message_post(body=_("Request reset to Draft."))
