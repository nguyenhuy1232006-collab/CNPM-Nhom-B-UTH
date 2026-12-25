from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError


class KnowledgeReference(models.Model):
    _name = "erp.knowledge.reference"
    _description = "Knowledge Reference"
    _order = "article_id, id desc"

    article_id = fields.Many2one(
        "erp.knowledge.article",
        string="Article",
        required=True,
        ondelete="restrict",
        index=True,
    )
    version_id = fields.Many2one(
        "erp.knowledge.article.version",
        string="Article Version",
        ondelete="restrict",
        index=True,
    )
    reference_type = fields.Selection(
        [
            ("file", "File"),
            ("article", "Article"),
            ("case", "Case"),
            ("link", "Link"),
        ],
        string="Reference Type",
        required=True,
        index=True,
    )
    name = fields.Char(
        string="Reference Name",
        required=True,
        index=True,
    )
    target_model = fields.Char(string="Target Model", index=True)
    target_res_id = fields.Integer(string="Target Record ID", index=True)
    attachment_id = fields.Many2one(
        "ir.attachment",
        string="Attachment",
        ondelete="restrict",
    )
    target_url = fields.Char(string="Target URL")
    source_version = fields.Char(string="Source Version", index=True)
    description = fields.Text(string="Description")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        ondelete="restrict",
        index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []

        for values in vals_list:
            vals = dict(values)
            article = self.env["erp.knowledge.article"].browse(
                vals.get("article_id")
            ).exists()

            if not article:
                raise ValidationError("A valid article is required.")

            article.ensure_one()
            article.check_access("write")

            if article.owner_id != self.env.user:
                raise AccessError(
                    "You can only add references to your own articles."
                )

            if article.state != "draft":
                raise AccessError(
                    "References can only be added to draft articles."
                )

            if vals.get("company_id") not in (
                None, False, article.company_id.id
            ):
                raise ValidationError(
                    "Reference and article must belong to the same company."
                )

            vals["company_id"] = article.company_id.id
            prepared.append(vals)

        return super().create(prepared)

    def write(self, vals):
        if {"article_id", "company_id"}.intersection(vals):
            raise AccessError(
                "Reference article and company cannot be changed."
            )

        for reference in self:
            reference.check_access("write")

            if reference.article_id.owner_id != self.env.user:
                raise AccessError(
                    "You can only edit references of your own articles."
                )

            if reference.article_id.state != "draft":
                raise AccessError(
                    "References of non-draft articles cannot be edited."
                )

        return super().write(vals)

    @api.constrains(
        "article_id",
        "version_id",
        "reference_type",
        "attachment_id",
        "target_url",
        "target_model",
        "target_res_id",
        "company_id",
    )
    def _check_reference(self):
        for reference in self:
            article = reference.article_id
            version = reference.version_id

            if article.company_id != reference.company_id:
                raise ValidationError(
                    "Reference and article must belong to the same company."
                )

            if version:
                if version.article_id != article:
                    raise ValidationError(
                        "The referenced version must belong to the selected article."
                    )
                if version.company_id != reference.company_id:
                    raise ValidationError(
                        "Reference and version must belong to the same company."
                    )

            if reference.reference_type == "file" and not reference.attachment_id:
                raise ValidationError("A file reference requires an attachment.")

            if reference.reference_type == "link" and not reference.target_url:
                raise ValidationError("A link reference requires a URL.")

            if reference.reference_type in ("article", "case"):
                if not reference.target_model or not reference.target_res_id:
                    raise ValidationError(
                        "An article or case reference requires a target model and record ID."
                    )

    @api.ondelete(at_uninstall=False)
    def _prevent_reference_deletion(self):
        raise AccessError(
            "References cannot be deleted. Preserve them as historical evidence."
        )
