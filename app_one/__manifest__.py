{
    'name': 'App One',
    'author': 'Ahmed Raafat',
    'version': '17.0.0.1.0',
    'depends': ['base', 'sale', 'account', 'contacts'
                ],
    'data': [
        'data/sequence.xml',
        'views/base_menu.xml',
        'views/property_views.xml',
        'views/owner_views.xml',
        'views/tag_views.xml',
        'views/property_history_view.xml',
        'views/sale_order_views.xml',
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'views/building_views.xml',
        'wizard/change_state_wizard_view.xml',
        'reports/property_report.xml',
    ],
    'assets':{
        'web.assets_backend' : ['app_one\static\src\css\property.css']
    },
    'installable': True,
    'application': True,
}