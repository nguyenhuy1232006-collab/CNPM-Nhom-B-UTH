from odoo import fields, models
from odoo.exceptions import AccessError, ValidationError


class KnowledgeReviewRejectWizard(models.TransientModel):
    _name = "erp.knowledge.review.reject.wizard"
    _description = "Reject Knowledge Review Request"

    review_request_id = fields.Many2one(
        "erp.knowledge.review.request",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()

        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_editor"
        ):
            raise AccessError("Only Knowledge Editors can reject review requests.")

        reason = (self.reason or "").strip()
        if not reason:
            raise ValidationError("A rejection reason is required.")

        self.review_request_id.action_reject(reason)
        return {"type": "ir.actions.act_window_close"}
