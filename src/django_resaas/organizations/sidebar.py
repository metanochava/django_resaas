# Organizations: the entity types, the entities and their branches (owned by organizations)
ALL = [
{
'MENU' : "Organizations",
'ICON' : "domain",

'SUBMENUS' : [

    {
        "menu": "EntityType",
        "icon": "apartment",  # mais semântico
        "role": "list_entitytype",
        "route": "list_entitytype",
        "add_role": "add_entitytype",
        "add_route": "add_entitytype",
        # 'crud': { 'module': 'django_resaas', 'model': 'EntityType' }
    },

    {
        "menu": "Entity",
        "icon": "domain",  # 🔥 empresa
        "role": "list_entity",
        "route": "list_entity",
        "add_role": "add_entity",
        "add_route": "add_entity",
        # 'crud': { 'module': 'django_resaas', 'model': 'Entity' }
    },

    {
        "menu": "Branch",
        "icon": "store",  # melhor que house
        "role": "list_branch",
        "route": "list_branch",
        "add_role": "add_branch",
        "add_route": "add_branch",
        # 'crud': { 'module': 'django_resaas', 'model': 'Branch' }
    },
],
},
]
