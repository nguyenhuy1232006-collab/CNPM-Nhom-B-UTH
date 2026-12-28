import difflib
import hashlib

from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError
from .markdown_utils import render_markdown


class KnowledgeArticleVersion(models.Model):
    _name = "erp.knowledge.article.version"
    _description = "Knowledge Article Version"
    _order = "article_id, version_no desc"

    article_id = fields.Many2one(
        "erp.knowledge.article",
        string="Article",
        required=True,
        ondelete="restrict",
        index=True,
    )
    version_no = fields.Integer(
        string="Version Number",
        required=True,
        index=True,
    )
    title_snapshot = fields.Char(
        string="Title Snapshot",
        required=True,
    )
    content_markdown = fields.Text(
        string="Markdown Content",
        required=True,
    )
    content_html = fields.Html(
        string="HTML Content",
        readonly=True,
        sanitize=True,
    )
    snapshot_hash = fields.Char(
        string="Snapshot Hash",
        required=True,
        readonly=True,
        copy=False,
        index=True,
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("pending_review", "Pending Review"),
            ("approved", "Approved"),
            ("current", "Current"),
            ("historical", "Historical"),
            ("rejected", "Rejected"),
        ],
        string="Version Status",
        default="draft",
        required=True,
        index=True,
    )

    change_reason = fields.Text(string="Change Reason")
    submitted_by = fields.Many2one(
        "res.users", string="Submitted By", ondelete="restrict"
    )
    submitted_at = fields.Datetime(string="Submitted At")
    reviewer_id = fields.Many2one(
        "res.users", string="Reviewer", ondelete="restrict"
    )
    reviewed_at = fields.Datetime(string="Reviewed At")
    review_reason = fields.Text(string="Review Reason")
    approved_by = fields.Many2one(
        "res.users", string="Approved By", ondelete="restrict"
    )
    published_at = fields.Datetime(string="Published At")

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        ondelete="restrict",
        index=True,
    )

    _version_no_uniq = models.Constraint(
        "UNIQUE(article_id, version_no)",
        "Version number must be unique for each article.",
    )
    _version_no_positive = models.Constraint(
        "CHECK(version_no > 0)",
        "Version number must be greater than zero.",
    )

    diff_text = fields.Text(
        string="Changes from Previous Version",
        compute="_compute_diff_text",
    )

    @api.depends("article_id", "version_no", "title_snapshot", "content_markdown")
    def _compute_diff_text(self):
        for version in self:
            previous = self.search([
                ("article_id", "=", version.article_id.id),
                ("version_no", "<", version.version_no),
            ], order="version_no desc", limit=1)

            old_text = ""
            if previous:
                old_text = (
                    f"# {previous.title_snapshot or ''}\n"
                    f"{previous.content_markdown or ''}"
                )

            new_text = (
                f"# {version.title_snapshot or ''}\n"
                f"{version.content_markdown or ''}"
            )

            version.diff_text = "\n".join(difflib.unified_diff(
                old_text.splitlines(),
                new_text.splitlines(),
                fromfile=f"version-{previous.version_no}" if previous else "empty",
                tofile=f"version-{version.version_no}",
                lineterm="",
            ))

    def action_restore_as_new_revision(self):
        self.ensure_one()
        self.check_access("read")

        article = self.article_id
        article.check_access("write")

        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_author"
        ):
            raise AccessError("Only Knowledge Authors can restore versions.")

        if article.owner_id != self.env.user:
            raise AccessError("You can only restore your own articles.")

        if article.state == "archived":
            raise UserError("Archived articles cannot be restored.")

        if self.state in ("draft", "pending_review"):
            raise UserError(
                "Only submitted or processed versions can be restored."
            )

        # Serialize version numbering and invalidate cached lock_version.
        self.env.cr.execute(
            "SELECT id FROM erp_knowledge_article WHERE id = %s FOR UPDATE",
            [article.id],
        )
        article.invalidate_recordset(["lock_version"])

        latest = self.search(
            [("article_id", "=", article.id)],
            order="version_no desc",
            limit=1,
        )
        next_number = (latest.version_no if latest else 0) + 1

        restored = self.create({
            "article_id": article.id,
            "version_no": next_number,
            "title_snapshot": self.title_snapshot,
            "content_markdown": self.content_markdown,
            "change_reason": f"Restored from version {self.version_no}",
        })

        article._set_workflow_values({
            "lock_version": article.lock_version + 1,
        })

        self.env["erp.knowledge.audit.log"]._record_event(
            event_type="version_restored",
            model_name=self._name,
            record_res_id=restored.id,
            operation="update",
            company_id=article.company_id.id,
            before_snapshot={
                "source_version_id": self.id,
                "source_version_no": self.version_no,
                "current_version_id": article.current_version_id.id or False,
            },
            after_snapshot={
                "restored_version_id": restored.id,
                "restored_version_no": restored.version_no,
                "state": "draft",
                "current_version_unchanged": True,
            },
            reason=f"Restored from version {self.version_no}",
        )

        return {
            "type": "ir.actions.act_window",
            "name": "Restored Draft Version",
            "res_model": self._name,
            "view_mode": "form",
            "res_id": restored.id,
            "target": "current",
        }

    def _set_workflow_values(self, vals):
        """Internal workflow-only update for protected version fields."""
        return super(KnowledgeArticleVersion, self).write(vals)

    def action_submit_for_review(self, proposed_scope=None):
        self.ensure_one()
        self.check_access("write")
        article = self.article_id
        article.check_access("write")

        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_author"
        ):
            raise AccessError("Only Knowledge Authors can submit versions.")
        if article.owner_id != self.env.user:
            raise AccessError("You can only submit your own article versions.")
        if self.state != "draft":
            raise UserError("Only draft versions can be submitted.")
        if article.state == "archived":
            raise UserError("Archived articles cannot be submitted.")

        return self.env["erp.knowledge.review.request"].create({
            "article_id": article.id,
            "version_id": self.id,
            "proposed_scope": proposed_scope or article.scope,
        })

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_author"
        ):
            raise AccessError(
                "Only Knowledge Authors can create article versions."
            )

        prepared_vals = []

        for values in vals_list:
            vals = dict(values)
            article_id = vals.get("article_id")

            if not article_id:
                raise ValidationError(
                    "An article is required to create a version."
                )

            article = self.env["erp.knowledge.article"].browse(article_id).exists()

            if not article:
                raise ValidationError("The selected article does not exist.")

            article.ensure_one()
            article.check_access("write")

            if article.owner_id != self.env.user:
                raise AccessError(
                    "You can only create versions for your own articles."
                )

            if article.state == "archived":
                raise UserError(
                    "You cannot create a version for an archived article."
                )

            if vals.get("company_id") not in (
                None, False, article.company_id.id
            ):
                raise AccessError(
                    "The version must belong to the article's company."
                )

            vals["company_id"] = article.company_id.id
            vals["state"] = "draft"

            title = vals.get("title_snapshot") or ""
            content = vals.get("content_markdown") or ""

            expected_hash = hashlib.sha256(
                f"{title}\n{content}".encode("utf-8")
            ).hexdigest()

            if vals.get("snapshot_hash") and vals["snapshot_hash"] != expected_hash:
                raise ValidationError(
                    "Snapshot hash does not match the submitted content."
                )

            vals["snapshot_hash"] = expected_hash
            vals["content_html"] = render_markdown(content)

            # Review and publication metadata are system-managed.
            for field_name in (
                "submitted_by",
                "submitted_at",
                "reviewer_id",
                "reviewed_at",
                "review_reason",
                "approved_by",
                "published_at",
            ):
                vals[field_name] = False

            prepared_vals.append(vals)

        return super().create(prepared_vals)

    def write(self, vals):
        if not vals:
            return True

        editable_fields = {
            "title_snapshot",
            "content_markdown",
            "change_reason",
        }

        forbidden_fields = set(vals) - editable_fields

        if forbidden_fields:
            raise AccessError(
                "Version status and system-managed fields "
                "cannot be modified directly."
            )

        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_author"
        ):
            raise AccessError(
                "Only Knowledge Authors can edit article versions."
            )

        for version in self:
            version.check_access("write")

            if version.state != "draft":
                raise UserError(
                    "Submitted or processed version snapshots are immutable."
                )

            if version.article_id.owner_id != self.env.user:
                raise AccessError(
                    "You can only edit versions of your own articles."
                )

            record_vals = dict(vals)

            if (
                "title_snapshot" in vals
                or "content_markdown" in vals
            ):
                title = vals.get(
                    "title_snapshot", version.title_snapshot
                ) or ""
                content = vals.get(
                    "content_markdown", version.content_markdown
                ) or ""

                record_vals["snapshot_hash"] = hashlib.sha256(
                    f"{title}\n{content}".encode("utf-8")
                ).hexdigest()
                record_vals["content_html"] = render_markdown(content)

            super(KnowledgeArticleVersion, version).write(record_vals)

        return True

    @api.ondelete(at_uninstall=False)
    def _prevent_version_deletion(self):
        if any(version.state != "draft" for version in self):
            raise UserError(
                "Submitted or processed version history cannot be deleted."
            )
