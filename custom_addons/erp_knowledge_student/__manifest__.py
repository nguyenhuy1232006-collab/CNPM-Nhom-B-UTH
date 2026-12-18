{
    'name': 'UTH Knowledge Management',
    'version': '19.0.1.0.0',
    'summary': 'Internal Knowledge Management System',
    'description': 'Knowledge management module developed for UTH Software Engineering project.',
    'category': 'Productivity',
    'author': 'UTH Group B',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/groups.xml',
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/knowledge_article_views.xml',
    ],
    'installable': True,
    'application': True,
}
