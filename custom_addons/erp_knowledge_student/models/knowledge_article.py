from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class KnowledgeArticle(models.Model):
    _name = "erp.knowledge.article"
    _description = "Knowledge Article"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "write_date desc, id desc"

    name = fields.Char(
        string="Article Title",
        required=True,
        tracking=True,
        index=True,
    )
    # Legacy fields retained for safe migration of existing records.
    title = fields.Char(
        string="Legacy Title",
        required=False,
        tracking=True,
    )
    topic = fields.Char(string="Legacy Topic", tracking=True)
    content = fields.Html(string="Legacy Content", sanitize=True)
    source_reference = fields.Char(string="Legacy Source Reference")
    code = fields.Char(string="Article Code", index=True)

    topic_id = fields.Many2one(
        "erp.knowledge.topic",
        string="Topic",
        required=True,
        ondelete="restrict",
        index=True,
    )
    parent_id = fields.Many2one(
        "erp.knowledge.article",
        string="Parent Article",
        ondelete="restrict",
        index=True,
    )
    tag_ids = fields.Many2many(
        "erp.knowledge.tag",
        "erp_knowledge_article_tag_rel",
        "article_id",
        "tag_id",
        string="Tags",
        copy=True,
    )
    child_ids = fields.One2many(
        "erp.knowledge.article",
        "parent_id",
        string="Child Articles",
    )
    review_request_ids = fields.One2many(
        "erp.knowledge.review.request",
        "article_id",
        string="Review Requests",
    )

    owner_id = fields.Many2one(
        "res.users",
        string="Owner",
        required=True,
        ondelete="restrict",
        index=True,
    )
    author_id = fields.Many2one(
        "res.users",
        string="Author",
        default=lambda self: self.env.user,
        required=True,
        ondelete="restrict",
        index=True,
    )

    department_key = fields.Char(string="Department Key")
    department_name_snapshot = fields.Char(
        string="Department Name Snapshot"
    )

    scope = fields.Selection(
        [
            ("private", "Private"),
            ("department", "Department"),
            ("company", "Company"),
        ],
        string="Access Scope",
        default="private",
        required=True,
        tracking=True,
        index=True,
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("published", "Published"),
            ("archived", "Archived"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        index=True,
    )

    current_version_id = fields.Many2one(
        "erp.knowledge.article.version",
        string="Current Version",
        ondelete="restrict",
    )
    lock_version = fields.Integer(
        string="Lock Version",
        default=0,
        required=True,
    )
    submitted_version_hash = fields.Char(
        string="Submitted Version Hash"
    )

    published_at = fields.Datetime(string="Published At")
    archived_at = fields.Datetime(string="Archived At")
    archive_reason = fields.Text(string="Archive Reason")

    replacement_article_id = fields.Many2one(
        "erp.knowledge.article",
        string="Replacement Article",
        ondelete="restrict",
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        ondelete="restrict",
        index=True,
    )

    def _set_workflow_values(self, vals):
        """Internal workflow-only update for protected article fields."""
        return super(KnowledgeArticle, self).write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group(
            "erp_knowledge_student.group_knowledge_author"
        ):
            raise AccessError("Only Knowledge Authors can create articles.")

        prepared_vals = []
        for values in vals_list:
            vals = dict(values)

            if vals.get("owner_id") not in (None, False, self.env.user.id):
                raise AccessError("You can only create articles owned by yourself.")

            if vals.get("author_id") not in (None, False, self.env.user.id):
                raise AccessError("The article author must be the current user.")

            if vals.get("company_id") not in (None, False, self.env.company.id):
                raise AccessError("You can only create articles in the current company.")

            if vals.get("state", "draft") != "draft":
                raise ValidationError("New articles must start in Draft state.")

            vals.update({
                "owner_id": self.env.user.id,
                "author_id": self.env.user.id,
                "company_id": self.env.company.id,
                "state": "draft",
            })
            prepared_vals.append(vals)

        return super().create(prepared_vals)

    def write(self, vals):
        protected_fields = {
            "owner_id",
            "author_id",
            "company_id",
            "state",
            "scope",
            "current_version_id",
            "lock_version",
            "submitted_version_hash",
            "published_at",
            "archived_at",
            "archive_reason",
        }

        if protected_fields.intersection(vals):
            raise AccessError(
                "Protected article fields can only be changed through business actions."
            )

        for article in self:
            if article.owner_id != self.env.user:
                raise AccessError("You can only edit articles owned by yourself.")

            if article.state != "draft":
                raise AccessError("Only Draft articles can be edited directly.")

            pending_version = self.env[
                "erp.knowledge.article.version"
            ].search_count([
                ("article_id", "=", article.id),
                ("state", "=", "pending_review"),
            ])

            if pending_version:
                raise UserError(
                    "This article has a version under review. "
                    "Cancel the review request before editing the article."
                )

        return super().write(vals)

    @api.constrains("parent_id", "company_id", "scope")
    def _check_article_parent(self):
        for article in self:
            parent = article.parent_id
            visited = set()

            while parent:
                if article.id and parent.id == article.id:
                    raise ValidationError(
                        "An article cannot be its own parent or descendant."
                    )

                if parent.id in visited:
                    raise ValidationError(
                        "Circular article hierarchy is not allowed."
                    )

                visited.add(parent.id)

                if parent.company_id != article.company_id:
                    raise ValidationError(
                        "Parent and child articles must belong to the same company."
                    )

                if parent.scope != article.scope:
                    raise ValidationError(
                        "Parent and child articles must have the same access scope."
                    )

                parent = parent.parent_id

    @api.constrains("current_version_id")
    def _check_current_version_article(self):
        for article in self:
            if (
                article.current_version_id
                and article.current_version_id.article_id != article
            ):
                raise ValidationError(
                    "The current version must belong to this article."
                )

    @api.constrains("topic_id", "company_id")
    def _check_topic_company(self):
        for article in self:
            if (
                article.topic_id
                and article.topic_id.company_id != article.company_id
            ):
                raise ValidationError(
                    "The topic and article must belong to the same company."
                )

    @api.constrains("state", "archive_reason")
    def _check_archive_reason(self):
        for article in self:
            if article.state == "archived" and not article.archive_reason:
                raise ValidationError(
                    "An archive reason is required when archiving an article."
                )

    @api.ondelete(at_uninstall=False)
    def _unlink_if_has_history(self):
        if self.env["erp.knowledge.article.version"].search_count(
            [("article_id", "in", self.ids)]
        ):
            raise ValidationError(
                "An article with version history cannot be deleted."
            )
