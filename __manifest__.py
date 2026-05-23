{
    'name': 'ENSAO – Gestion des Paiements',
    'version': '1.0',
    'category': 'Accounting',
    'summary': 'Gestion des paiements de déplacements et vacations',
    'author': 'ENSAO',
    'depends': ['base', 'mail'],
    'data': [
    "security/security.xml",
    "security/ir.model.access.csv",
    # ✅ Reports
    "report/ensao_payment_receipt_report.xml",
    "report/ensao_payment_receipt_template.xml",
    # ✅ actions + views FIRST
    "views/data/sequence.xml",
    "views/data/ensao_payment_sequence.xml",
    "views/payment_request_views.xml",
    "views/ensao_payment_views.xml",

    # ✅ menus LAST
    "views/menu.xml",
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
