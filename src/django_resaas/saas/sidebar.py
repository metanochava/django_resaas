ALL = [
{
'MENU' : "Engine",
'ICON' : "hub",  # 🔥 mais dev

'SUBMENUS' : [
    {
        "menu": "Dashboard",
        "icon": "space_dashboard",  # mais moderno
        "role": "view_django_resaas_dashboard",
        "route": "view_django_resaas_dashboard",
    },
    {
        # Rota já registada em quasar_resaas/router/restRoutes.js
        # ("view_core_dashboard" -> pages/core/DashBoard.vue, "Access
        # Control Dashboard") mas sem entrada de sidebar nenhuma e sem
        # a permissão sequer existir na BD - página inacessível por
        # completo (nem por menu nem por URL directo). Regista-se
        # também a permissão em MODULE_PERMISSIONS (saas/core/
        # signals/permissions.py), tal como já acontece para
        # view_hr_dashboard/view_django_resaas_dashboard.
        "menu": "Access Control",
        "icon": "admin_panel_settings",
        "role": "view_core_dashboard",
        "route": "view_core_dashboard",
    },
    {
        "menu": "Permission",
        "icon": "verified_user",  # 🔥 segurança
        "role": "list_permission",
        "route": "list_permission",
        "add_role": "add_permission",
        "add_route": "add_permission",
        # 'crud': { 'module': 'auth', 'model': 'Permission' }
    },
    {
        "menu": "Group",
        "icon": "groups",  # melhor que group
        "role": "list_group",
        "route": "list_group",
        "add_role": "add_group",
        "add_route": "add_group",
        # 'crud': { 'module': 'auth', 'model': 'Group' }
    },
    {
        "menu": "Translation",
        "icon": "translate",
        "role": "list_translation",
        "route": "list_translation",
        "add_role": "add_translation",
        "add_route": "add_translation",
        # 'crud': { 'module': 'django_resaas', 'model': 'Translation' }
    },
    {
        # Form Engine (saas/core/forms): the forms' layers and versions
        "menu": "Forms",
        "icon": "dynamic_form",
        "role": "list_formdefinition",
        "route": "list_formdefinition",
    },
    {
        "menu": "App",
        "icon": "view_module",
        "role": "list_app",
        "route": "list_app",
        "add_role": "add_app",
        "add_route": "add_app",
        # "crud": { "module": "django_resaas", "model": "App"  }
    },
    {
        "menu": "Model",
        "icon": "data_object",  # 🔥 DEV PERFEITO
        "role": "list_model",
        "route": "list_model",
        "add_role": "add_model",
        "add_route": "add_model",
        # 'crud': { 'module': 'django_resaas', 'model': 'Model' }
    }, 
    {
        "menu": "Cometario",
        "icon": "chat_bubble_outline",
        "role": "list_cometario",
        "route": "list_cometario",
        "add_role": "add_cometario",
        "add_route": "add_cometario",
        # 'crud': { 'module': 'django_resaas', 'model': 'Cometario' }
    },

    {
        "menu": "Crud",
        "icon": "build",  # 🔥 melhor que construction
        "role": "view_crud",
        "route": "view_crud",
    },

    {
        "menu": "Scaffold",
        "icon": "developer_mode",  # 🔥 MUITO BOM
        "role": "view_scaffold",
        "route": "view_scaffold",
    }
]
}
]