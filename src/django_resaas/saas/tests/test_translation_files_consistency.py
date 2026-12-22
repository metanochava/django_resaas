"""Every lang module (pt-pt and en-us) has the same keys, in alphabetical order,
English keys only (no accented text), and every tdc() text has a pt-pt entry.
The check is the audit_translations command itself."""
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from django_resaas.saas.management.commands.audit_translations import sort_key


@pytest.mark.django_db
def test_audit_translations_passes():
    from django_resaas.saas.models.language import Language

    Language.objects.get_or_create(code="pt-pt", defaults={"name": "Português"})
    Language.objects.get_or_create(code="en-us", defaults={"name": "English"})
    out = StringIO()
    call_command("audit_translations", stdout=out)
    assert "translation files are consistent" in out.getvalue()


def test_lang_keys_are_english_and_sorted():
    import ast
    import glob
    import os

    import django_resaas

    root = os.path.dirname(django_resaas.__file__)
    for path in glob.glob(os.path.join(root, "*", "lang", "*.py")):
        tree = ast.parse(open(path, encoding="utf-8").read())
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "key_value" for t in node.targets):
                keys = [k.value for k in node.value.keys if isinstance(k, ast.Constant)]
                accented = [k for k in keys if any(ord(c) > 127 for c in k) and k not in ("System ready 🚀", "Click: profiles · Double-click: reload permissions")]
                assert not accented, f"{path}: accented keys {accented}"
                assert keys == sorted(keys, key=sort_key), f"{path}: keys not in alphabetical order"
