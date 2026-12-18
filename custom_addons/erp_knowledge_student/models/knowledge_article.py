
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class KnowledgeArticle(models.Model):
    _name = 'erp.knowledge.article'
    _description = 'Knowledge Article'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'write_date desc, id desc'

    title = fields.Char(
        string='Title',
        required=True,
        tracking=True,
    )

    content = fields.Html(
        string='Content',
        sanitize=True,
    )

    topic = fields.Char(
        string='Topic',
        tracking=True,
    )

    author_id = fields.Many2one(
        'res.users',
        string='Author',
        default=lambda self: self.env.user,
        required=True,
    )

    source_reference = fields.Char(string='Source Reference')

    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('pending_review', 'Pending Review'),
            ('published', 'Published'),
            ('archived', 'Archived'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
        index=True,
    )

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True,
    )

    def _check_author(self):
        if not self.env.user.has_group(
            'erp_knowledge_student.group_knowledge_author'
        ):
            raise AccessError(_('Only Knowledge Authors can perform this action.'))

        for article in self:
            if article.author_id != self.env.user:
                raise AccessError(_('You can only manage your own articles.'))

    def _check_reviewer(self):
        if not self.env.user.has_group(
            'erp_knowledge_student.group_knowledge_reviewer'
        ):
            raise AccessError(_('Only Knowledge Reviewers can perform this action.'))

    def action_submit_review(self):
        for article in self:
            article._check_author()
            if article.state != 'draft':
                raise UserError(_('Only draft articles can be submitted.'))

        super(KnowledgeArticle, self).write({'state': 'pending_review'})
        return True

    def action_approve(self):
        self._check_reviewer()

        for article in self:
            if article.state != 'pending_review':
                raise UserError(_('Only pending articles can be approved.'))

        super(KnowledgeArticle, self).write({'state': 'published'})
        return True

    def action_reject(self):
        self._check_reviewer()

        for article in self:
            if article.state != 'pending_review':
                raise UserError(_('Only pending articles can be rejected.'))

        super(KnowledgeArticle, self).write({'state': 'draft'})
        return True

    def action_archive(self):
        self._check_reviewer()

        for article in self:
            if article.state != 'published':
                raise UserError(_('Only published articles can be archived.'))

        super(KnowledgeArticle, self).write({'state': 'archived'})
        return True

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.user.has_group(
            'erp_knowledge_student.group_knowledge_author'
        ):
            raise AccessError(_('Only Knowledge Authors can create articles.'))

        for vals in vals_list:
            vals['author_id'] = self.env.user.id
            vals['state'] = 'draft'

        return super().create(vals_list)

    def write(self, vals):
        protected_fields = {'state', 'author_id', 'company_id'}

        if protected_fields.intersection(vals):
            raise AccessError(
                _('These fields can only be changed through approved workflows.')
            )

        if not self.env.user.has_group(
            'erp_knowledge_student.group_knowledge_author'
        ):
            raise AccessError(_('Only Knowledge Authors can edit articles.'))

        for article in self:
            article._check_author()
            if article.state != 'draft':
                raise AccessError(
                    _('Only draft articles can be edited.')
                )

        return super().write(vals)
