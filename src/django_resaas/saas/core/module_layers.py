"""Layer of each installed module: core, operational or vertical.

Presentation metadata for the Modules page (resaasapps list): it groups the
cards and never grants access. Permissions and module activation still decide
what a user can do. Keys are the names as they appear in settings.MY_APPS;
a module that is not listed is 'operational'.
"""

CORE = "core"
OPERATIONAL = "operational"
VERTICAL = "vertical"

MODULE_LAYERS = {
    # infrastructure and management of the platform
    "django_resaas.saas": CORE,
    "django_resaas.notifications": CORE,
    "django_resaas.documents": CORE,
    "django_resaas.reports": CORE,
    "django_resaas.useraccess": CORE,
    "django_resaas.settings": CORE,
    "django_resaas.menu": CORE,
    "hr": CORE,
    "django_resaas.workflow": CORE,
    # horizontal operations, reusable by any vertical
    "catalog": OPERATIONAL,
    "inventory": OPERATIONAL,
    "sales": OPERATIONAL,
    "purchases": OPERATIONAL,
    "crm": OPERATIONAL,
    "accounting": OPERATIONAL,
    # sector-specific modules
    "saude": VERTICAL,
    "farmacia": VERTICAL,
    "academica": VERTICAL,
    "pedagogica": VERTICAL,
    "laboratorio": VERTICAL,
    "hospitality": VERTICAL,
}


def module_layer(app_name):
    return MODULE_LAYERS.get(app_name, OPERATIONAL)
