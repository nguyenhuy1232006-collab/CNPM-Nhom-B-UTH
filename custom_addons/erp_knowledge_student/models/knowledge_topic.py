from odoo import api, fields, models
from odoo.exceptions import ValidationError


class KnowledgeTopic(models.Model):
    _name = "erp.knowledge.topic"
    _description = "Knowledge Topic"
    _order = "sequence, name, id"

    name = fields.Char(
        string="Topic Name",
        required=True,
    )
    code = fields.Char(
        string="Topic Code",
        required=True,
        index=True,
    )
    description = fields.Text(string="Description")

    parent_id = fields.Many2one(
        "erp.knowledge.topic",
        string="Parent Topic",
        ondelete="restrict",
        index=True,
    )
    child_ids = fields.One2many(
        "erp.knowledge.topic",
        "parent_id",
        string="Child Topics",
    )

    active = fields.Boolean(
        string="Active",
        default=True,
        required=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        ondelete="restrict",
    )

    _topic_code_company_uniq = models.Constraint(
        "UNIQUE(code, company_id)",
        "Topic code must be unique within a company.",
    )

    @api.constrains("parent_id", "company_id")
    def _check_parent_topic(self):
        for topic in self:
            parent = topic.parent_id
            visited = set()

            while parent:
                if topic.id and parent.id == topic.id:
                    raise ValidationError(
                        "A topic cannot be its own parent or descendant."
                    )

                if parent.id in visited:
                    raise ValidationError(
                        "Circular topic hierarchy is not allowed."
                    )

                visited.add(parent.id)

                if parent.company_id != topic.company_id:
                    raise ValidationError(
                        "Parent and child topics must belong to the same company."
                    )

                parent = parent.parent_id

    @api.ondelete(at_uninstall=False)
    def _unlink_if_in_use(self):
        if self.env["erp.knowledge.article"].search_count(
            [("topic_id", "in", self.ids)]
        ):
            raise ValidationError(
                "A topic used by an article cannot be deleted."
            )
