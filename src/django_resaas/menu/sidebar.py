# Menu: the phone tabs of each entity type and of each entity (owned by menu)
ALL = [
{
'MENU' : "Menus",
'ICON' : "tab",

'SUBMENUS' : [

    {
        # the phone's bottom tabs: Root edits the Entity Types' (template)
        "menu": "Phone tabs",
        "icon": "tab",
        "role": "list_entitytypemobiletab",
        "route": "list_entitytypemobiletab",
    },

    {
        # ... and an Entity's Admin its own (replacing the type's)
        "menu": "My phone tabs",
        "icon": "tab",
        "role": "list_entitymobiletab",
        "route": "list_entitymobiletab",
    },
],
},
]
