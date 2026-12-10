# Reports: the printers each document is printed on (owned by reports)
ALL = [
{
'MENU' : "Reports",
'ICON' : "print",

'SUBMENUS' : [

    {
        # the Branch's printers and the paper each document comes out on
        "menu": "Printers",
        "icon": "print",
        "role": "list_printer",
        "route": "list_printer",
    },
],
},
]
