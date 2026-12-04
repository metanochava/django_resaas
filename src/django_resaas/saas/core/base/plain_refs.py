"""Plain-id references: an attribute that reads/writes an object while the
database column holds only its id (no foreign key).

Used where a FK would create a migration cycle between apps (for example
useraccess.User preferences, organizations.Person): the target app depends
on the model that declares the reference, so the FK is replaced by an id.
"""

import importlib


def plain_id_reference(id_field, model_module, model_name):
    def getter(self):
        pk = getattr(self, id_field)
        if not pk:
            return None
        model = getattr(importlib.import_module(model_module), model_name)
        return model.objects.filter(pk=pk).first()

    def setter(self, value):
        setattr(self, id_field, value.pk if value is not None else None)

    return property(getter, setter)
