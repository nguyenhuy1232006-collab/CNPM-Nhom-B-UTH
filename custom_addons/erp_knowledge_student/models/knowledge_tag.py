from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError


class KnowledgeTag(models.Model):
    _name = "erp.knowledge.tag"
    _description = "Knowledge Tag"
    _order = "name, id"

    name = fields.Char(
        string="Tag Name",
        required=True,
        index=True,
    )
    code = fields.Char(
        string="Tag Code",
        required=True,
        index=True,
    )
    description = fields.Text(string="Description")
    active = fields.Boolean(
        string="Active",
        default=True,
        required=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        ondelete="restrict",
        index=True,
    )

    _tag_code_company_uniq = models.Constraint(
        "UNIQUE(code, company_id)",
        "Tag code must be unique within a company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.su and not self.env.user.has_group(
    "erp_knowledge_student.group_knowledge_editor"
):
            raise AccessError("Only Editors or Managers can create tags.")

        prepared = []
        for values in vals_list:
            vals = dict(values)
            if vals.get("company_id") not in (
                None, False, self.env.company.id
            ):
                raise AccessError("You can only create tags in the current company.")

            vals["company_id"] = self.env.company.id
            prepared.append(vals)

        return super().create(prepared)

    def write(self, vals):
        if not self.env.su and not self.env.user.has_group(
    "erp_knowledge_student.group_knowledge_editor"
):
            raise AccessError("Only Editors or Managers can update tags.")

        if "company_id" in vals:
            raise AccessError("A tag's company cannot be changed.")

        return super().write(vals)

    @api.constrains("name", "code")
    def _check_name_code(self):
        for tag in self:
            if not tag.name.strip() or not tag.code.strip():
                raise ValidationError("Tag name and code cannot be empty.")

    @api.ondelete(at_uninstall=False)
    def _prevent_tag_deletion(self):
        if self.env["erp.knowledge.article"].search_count([
            ("tag_ids", "in", self.ids)
        ]):
            raise ValidationError(
                "A tag used by an article cannot be deleted. Archive it instead."
            )
