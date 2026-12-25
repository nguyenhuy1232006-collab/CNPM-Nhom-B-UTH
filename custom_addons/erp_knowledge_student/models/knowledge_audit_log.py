import json
import uuid

from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError


class KnowledgeAuditLog(models.Model):
    _name = "erp.knowledge.audit.log"
    _description = "Knowledge Audit Log"
    _order = "event_at desc, id desc"

    event_type = fields.Char(required=True, index=True)
    actor_id = fields.Many2one(
        "res.users", ondelete="restrict", index=True,
    )
    model_name = fields.Char(required=True, index=True)
    record_res_id = fields.Integer(index=True)
    operation = fields.Selection(
        [
            ("create", "Create"),
            ("update", "Update"),
            ("submit", "Submit"),
            ("approve", "Approve"),
            ("reject", "Reject"),
            ("archive", "Archive"),
            ("accept", "Accept"),
            ("expire", "Expire"),
        ],
        required=True,
        index=True,
    )
    before_snapshot = fields.Text()
    after_snapshot = fields.Text()
    reason = fields.Text()
    correlation_id = fields.Char(index=True)
    event_at = fields.Datetime(
        required=True, default=fields.Datetime.now, index=True,
    )
    company_id = fields.Many2one(
        "res.company", required=True,
        ondelete="restrict", index=True,
    )

    @api.model
    def _record_event(
        self, event_type, model_name, record_res_id, operation,
        company_id, before_snapshot=None, after_snapshot=None, reason=None,
    ):
        allowed = {
            "create", "update", "submit", "approve",
            "reject", "archive", "accept", "expire",
        }
        if operation not in allowed:
            raise ValidationError("Invalid audit operation.")
        if not event_type or not model_name or not company_id:
            raise ValidationError("Audit event information is incomplete.")

        def serialize(value):
            if value is None:
                return None
            if isinstance(value, str):
                return value
            return json.dumps(
                value, ensure_ascii=False, sort_keys=True,
                separators=(",", ":"),
            )

        correlation_id = str(uuid.uuid4())
        event_at = fields.Datetime.now()

        self.env.cr.execute(
            """
            INSERT INTO erp_knowledge_audit_log
                (event_type, actor_id, model_name, record_res_id,
                 operation, before_snapshot, after_snapshot, reason,
                 correlation_id, event_at, company_id,
                 create_uid, create_date, write_uid, write_date)
            VALUES
                (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                 %s, %s, %s, %s)
            RETURNING id
            """,
            [
                event_type, self.env.uid or None, model_name,
                record_res_id, operation,
                serialize(before_snapshot), serialize(after_snapshot),
                reason, correlation_id, event_at, company_id,
                self.env.uid or None, event_at,
                self.env.uid or None, event_at,
            ],
        )
        return self.env.cr.fetchone()[0]

    @api.model_create_multi
    def create(self, vals_list):
        raise AccessError("Audit logs can only be created internally.")

    def write(self, vals):
        raise AccessError("Audit logs are immutable.")

    def unlink(self):
        raise AccessError("Audit logs cannot be deleted.")
