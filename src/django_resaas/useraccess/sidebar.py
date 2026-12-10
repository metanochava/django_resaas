# Users: the system users (owned by useraccess)
ALL = [
{
'MENU' : "Users",
'ICON' : "account_circle",

'SUBMENUS' : [

    {
        "menu": "User",
        "icon": "account_circle",  # mais moderno
        "role": "list_user",
        "route": "list_user",
        "add_role": "add_user",
        "add_route": "add_user",
        # 'crud': { 'module': 'django_resaas', 'model': 'User' }
    },
],
},
]
