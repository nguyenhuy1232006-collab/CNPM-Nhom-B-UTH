import hashlib
import json

from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class KnowledgeReviewRequest(models.Model):
    _name = "erp.knowledge.review.request"
    _description = "Knowledge Review Request"
    _order = "submitted_at desc, id desc"

    article_id = fields.Many2one(
        "erp.knowledge.article", required=True,
        ondelete="restrict", index=True,
    )
    version_id = fields.Many2one(
        "erp.knowledge.article.version", required=True,
        ondelete="restrict", index=True,
    )
    submitter_id = fields.Many2one(
        "res.users", required=True,
        ondelete="restrict", index=True,
    )
    reviewer_id = fields.Many2one(
        "res.users", ondelete="restrict", index=True,
    )
    submitted_snapshot = fields.Text(
        required=True, copy=False, readonly=True,
    )
    snapshot_hash = fields.Char(
        required=True, readonly=True, copy=False, index=True,
    )
    submitted_scope = fields.Selection(
        [("private", "Private"), ("department", "Department"),
         ("company", "Company")],
        required=True,
    )
    proposed_scope = fields.Selection(
        [("private", "Private"), ("department", "Department"),
         ("company", "Company")],
        required=True,
    )
    state = fields.Selection(
        [("pending", "Pending"), ("approved", "Approved"),
         ("rejected", "Rejected"), ("cancelled", "Cancelled")],
        default="pending", required=True, index=True,
    )
    decision_reason = fields.Text(readonly=True)
    submitted_at = fields.Datetime(
        required=True, default=fields.Datetime.now,
    )
    decided_at = fields.Datetime(readonly=True)
    company_id = fields.Many2one(
        "res.company", required=True,
        default=lambda self: self.env.company,
        ondelete="restrict", index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []

        for incoming in vals_list:
            vals = dict(incoming)
            article = self.env["erp.knowledge.article"].browse(
                vals.get("article_id")
            ).exists()
            version = self.env["erp.knowledge.article.version"].browse(
                vals.get("version_id")
            ).exists()

            if not article or not version:
                raise ValidationError("A valid article and version are required.")

            article.ensure_one()
            version.ensure_one()
            article.check_access("write")
            version.check_access("write")

            if article.owner_id != self.env.user:
                raise AccessError("You can only submit your own articles.")

            if version.article_id != article:
                raise ValidationError("The version does not belong to this article.")

            if version.state != "draft" or article.state == "archived":
                raise UserError("Only a draft version of an active article can be submitted.")

            if version.company_id != article.company_id:
                raise ValidationError("Article and version companies must match.")

            proposed_scope = vals.get("proposed_scope") or article.scope
            if proposed_scope not in ("private", "department", "company"):
                raise ValidationError("Invalid proposed access scope.")

            if proposed_scope == "private":
                raise UserError(
                    "Private articles do not enter the review queue."
                )

            # Increment the article lock before capturing the submission snapshot.
            article._set_workflow_values({
                "lock_version": article.lock_version + 1,
            })

            snapshot = {
                "article_id": article.id,
                "version_id": version.id,
                "version_no": version.version_no,
                "title": version.title_snapshot,
                "content_markdown": version.content_markdown,
                "version_hash": version.snapshot_hash,
                "article_lock_version": article.lock_version,
                "submitted_scope": article.scope,
                "proposed_scope": proposed_scope,
            }

            snapshot_text = json.dumps(
                snapshot,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            snapshot_hash = hashlib.sha256(
                snapshot_text.encode("utf-8")
            ).hexdigest()

            vals.update({
                "article_id": article.id,
                "version_id": version.id,
                "submitter_id": self.env.user.id,
                "reviewer_id": False,
                "submitted_snapshot": snapshot_text,
                "snapshot_hash": snapshot_hash,
                "submitted_scope": article.scope,
                "proposed_scope": proposed_scope,
                "state": "pending",
                "decision_reason": False,
                "submitted_at": fields.Datetime.now(),
                "decided_at": False,
                "company_id": article.company_id.id,
            })
            prepared.append(vals)

        requests = super().create(prepared)

        for request in requests:
            request.version_id._set_workflow_values({
                "state": "pending_review",
                "submitted_by": self.env.user.id,
                "submitted_at": request.submitted_at,
                "reviewer_id": False,
                "reviewed_at": False,
                "review_reason": False,
                "approved_by": False,
                "published_at": False,
            })
            request.article_id._set_workflow_values({
                "submitted_version_hash": request.version_id.snapshot_hash,
            })
            self.env["erp.knowledge.audit.log"]._record_event(
                event_type="review_submitted",
                model_name=request._name,
                record_res_id=request.id,
                operation="submit",
                company_id=request.company_id.id,
                after_snapshot={
                    "article_id": request.article_id.id,
                    "version_id": request.version_id.id,
                    "version_no": request.version_id.version_no,
                    "state": "pending",
                    "proposed_scope": request.proposed_scope,
                },
            )

        return requests

    def read(self, fields=None, load="_classic_read"):
        result = super().read(fields=fields, load=load)

        if fields is None or "submitted_snapshot" in fields:
            allowed_ids = set(
                self.filtered(
                    lambda request:
                    request.submitter_id == self.env.user
                    or request.reviewer_id == self.env.user
                ).ids
            )
            for values in result:
                if values.get("id") not in allowed_ids:
                    values["submitted_snapshot"] = False

        return result

    def write(self, vals):
        if vals:
            raise AccessError(
                "Review requests can only be changed through workflow actions."
            )
        return True

    def unlink(self):
        raise AccessError("Review requests are retained as workflow history.")

    def _lock_for_workflow(self):
        """Serialize concurrent operations on this review request."""
        self.ensure_one()
        self.flush_recordset(["state", "reviewer_id"])
        self.env.cr.execute(
            "SELECT id FROM erp_knowledge_review_request WHERE id = %s FOR UPDATE",
            [self.id],
        )
        self.invalidate_recordset([
            "state", "reviewer_id", "submitter_id",
            "article_id", "version_id",
        ])

    def _lock_article_for_workflow(self):
        """Serialize publication against concurrent article changes."""
        self.ensure_one()
        article = self.article_id
        article.flush_recordset([
            "state", "lock_version", "submitted_version_hash",
            "current_version_id", "scope",
        ])
        self.env.cr.execute(
            "SELECT id FROM erp_knowledge_article WHERE id = %s FOR UPDATE",
            [article.id],
        )
        article.invalidate_recordset([
            "state", "lock_version", "submitted_version_hash",
            "current_version_id", "scope",
        ])
        self.version_id.invalidate_recordset(["state", "snapshot_hash"])
        return article

    def _check_editor(self):
        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_editor"
        ):
            raise AccessError("Only Knowledge Editors can process review requests.")

    def action_claim(self):
        self.ensure_one()
        self._check_editor()
        self.check_access("write")
        self._lock_for_workflow()

        if self.state != "pending":
            raise UserError("Only pending requests can be claimed.")
        if self.submitter_id == self.env.user:
            raise AccessError("You cannot review your own submission.")
        if self.reviewer_id and self.reviewer_id != self.env.user:
            raise UserError("This request has already been claimed.")

        # Internal workflow update: Editor must not receive general
        # write access to submitted versions.
        self.version_id.sudo()._set_workflow_values({
            "reviewer_id": self.env.user.id,
        })

        result = super(KnowledgeReviewRequest, self).write({
            "reviewer_id": self.env.user.id,
        })

        self.env["erp.knowledge.audit.log"]._record_event(
            event_type="review_claimed",
            model_name=self._name,
            record_res_id=self.id,
            operation="update",
            company_id=self.company_id.id,
            after_snapshot={
                "reviewer_id": self.env.user.id,
                "state": self.state,
            },
        )
        return result

    def _check_assigned_reviewer(self):
        self.ensure_one()
        self._check_editor()

        if self.state != "pending":
            raise UserError("This review request is no longer pending.")

        if self.submitter_id == self.env.user:
            raise AccessError("You cannot review your own submission.")

        if self.reviewer_id != self.env.user:
            raise AccessError("Claim this review request before processing it.")

    def action_approve(self, reason=None):
        self.ensure_one()
        self.check_access("write")
        self._lock_for_workflow()
        article = self._lock_article_for_workflow()
        self._check_assigned_reviewer()

        version = self.version_id
        snapshot = json.loads(self.submitted_snapshot or "{}")

        if (
            snapshot.get("version_hash") != version.snapshot_hash
            or snapshot.get("article_lock_version") != article.lock_version
            or article.submitted_version_hash != version.snapshot_hash
        ):
            raise UserError(
                "Version conflict detected. Approval is blocked because "
                "the article changed after submission."
            )

        if version.state != "pending_review":
            raise UserError("The version is no longer awaiting review.")

        reason = (reason or "").strip()
        now = fields.Datetime.now()
        old_version = article.current_version_id

        if old_version and old_version != version:
            old_version._set_workflow_values({"state": "historical"})

        version._set_workflow_values({
            "state": "current",
            "reviewer_id": self.env.user.id,
            "reviewed_at": now,
            "review_reason": reason or False,
            "approved_by": self.env.user.id,
            "published_at": now,
        })

        article._set_workflow_values({
            "current_version_id": version.id,
            "state": "published",
            "scope": self.proposed_scope,
            "published_at": now,
            "submitted_version_hash": False,
        })

        result = super(KnowledgeReviewRequest, self).write({
            "state": "approved",
            "reviewer_id": self.env.user.id,
            "decision_reason": reason or False,
            "decided_at": now,
        })
        self.env["erp.knowledge.audit.log"]._record_event(
            event_type="review_approved",
            model_name=self._name,
            record_res_id=self.id,
            operation="approve",
            company_id=self.company_id.id,
            before_snapshot={"state": "pending"},
            after_snapshot={
                "state": "approved",
                "article_id": article.id,
                "version_id": version.id,
                "published_scope": article.scope,
            },
            reason=reason or None,
        )
        return result

    def action_open_reject_wizard(self):
        self.ensure_one()
        self.check_access("write")
        self._check_assigned_reviewer()

        return {
            "type": "ir.actions.act_window",
            "name": "Reject Review Request",
            "res_model": "erp.knowledge.review.reject.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_review_request_id": self.id,
            },
        }

    def action_reject(self, reason):
        self.ensure_one()
        self.check_access("write")
        self._lock_for_workflow()
        self._lock_article_for_workflow()
        self._check_assigned_reviewer()

        reason = (reason or "").strip()
        if not reason:
            raise ValidationError("A rejection reason is required.")

        now = fields.Datetime.now()

        self.version_id._set_workflow_values({
            "state": "rejected",
            "reviewer_id": self.env.user.id,
            "reviewed_at": now,
            "review_reason": reason,
        })

        result = super(KnowledgeReviewRequest, self).write({
            "state": "rejected",
            "decision_reason": reason,
            "decided_at": now,
        })
        self.env["erp.knowledge.audit.log"]._record_event(
            event_type="review_rejected",
            model_name=self._name,
            record_res_id=self.id,
            operation="reject",
            company_id=self.company_id.id,
            before_snapshot={"state": "pending"},
            after_snapshot={
                "state": "rejected",
                "article_id": self.article_id.id,
                "version_id": self.version_id.id,
            },
            reason=reason,
        )
        return result

    def action_cancel(self):
        self.ensure_one()
        self.check_access("read")
        self._lock_for_workflow()
        self._lock_article_for_workflow()

        if self.submitter_id != self.env.user:
            raise AccessError("Only the submitter can cancel this request.")

        if self.state != "pending":
            raise UserError("Only pending requests can be cancelled.")

        self.version_id._set_workflow_values({
            "state": "draft",
            "submitted_by": False,
            "submitted_at": False,
            "reviewer_id": False,
            "reviewed_at": False,
            "review_reason": False,
        })

        self.article_id._set_workflow_values({
            "submitted_version_hash": False,
            "lock_version": self.article_id.lock_version + 1,
        })

        result = super(
            KnowledgeReviewRequest,
            self.sudo(),
        ).write({
            "state": "cancelled",
            "decided_at": fields.Datetime.now(),
        })
        self.env["erp.knowledge.audit.log"]._record_event(
            event_type="review_cancelled",
            model_name=self._name,
            record_res_id=self.id,
            operation="update",
            company_id=self.company_id.id,
            before_snapshot={"state": "pending"},
            after_snapshot={
                "state": "cancelled",
                "article_id": self.article_id.id,
                "version_id": self.version_id.id,
            },
        )
        return result

    @api.constrains("article_id", "version_id", "company_id")
    def _check_article_version(self):
        for request in self:
            if request.version_id.article_id != request.article_id:
                raise ValidationError("The submitted version must belong to the selected article.")
            if request.article_id.company_id != request.company_id:
                raise ValidationError("The request and article must belong to the same company.")
            if request.version_id.company_id != request.company_id:
                raise ValidationError("The request and version must belong to the same company.")

    @api.constrains("submitter_id", "reviewer_id")
    def _check_reviewer(self):
        for request in self:
            if request.reviewer_id and request.submitter_id == request.reviewer_id:
                raise ValidationError("An author cannot review their own submission.")

    @api.constrains("state", "decision_reason", "decided_at")
    def _check_decision(self):
        for request in self:
            if request.state in ("approved", "rejected", "cancelled") and not request.decided_at:
                raise ValidationError("A decision timestamp is required.")
            if request.state == "rejected" and not (request.decision_reason or "").strip():
                raise ValidationError("A reason is required when rejecting a submission.")
