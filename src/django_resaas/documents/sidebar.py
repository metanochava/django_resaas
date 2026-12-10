# Documents: the files stored by the platform (owned by documents)
ALL = [
{
'MENU' : "Documents",
'ICON' : "folder",

'SUBMENUS' : [

    {
        "menu": "File",
        "icon": "folder_open",  # melhor UX
        "role": "list_file",
        "route": "list_file",
        "add_role": "add_file",
        "add_route": "add_file",
        # 'crud': { 'module': 'django_resaas', 'model': 'File' }
    },
],
},
]
