{
    "name": "ERP Knowledge Student",
    "version": "19.0.1.0.0",
    "category": "Knowledge",
    "summary": "Student Knowledge module scaffold for Odoo 19.0",
    "author": "CNPM-Nhom-B-UTH",
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/knowledge_security.xml",
        "security/ir.model.access.csv",
        "security/rules.xml",
        "views/knowledge_views.xml",
        "views/mf03_mf05_views.xml",
        "views/knowledge_menus.xml",
        "data/knowledge_data.xml",
    ],
    "demo": [
        "demo/knowledge_demo.xml",
    ],
    "installable": True,
    "application": True,
}
