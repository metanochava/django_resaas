"""Audit the translations of every installed app, for the languages in the database.

The languages are the ``Language`` rows (for example pt-pt and en-us). A language
has its translations in two places, both used at runtime by Translate.tdc:

- the ``Translation`` rows of the language;
- the ``<app>/lang/<code>.py`` modules, where the code is the language code
  without the dash (pt-pt -> ptpt.py, en-us -> enus.py).

Checks:

- every lang module of a language has the same keys as the other languages'
  modules of the same app, with no duplicates and in alphabetical order;
- every literal text passed to ``tdc()`` / ``Translate.tdc()`` in the Python code
  of the installed apps, and to ``tdc()`` in the frontend sources listed in the
  FRONTEND_SRC_ROOT environment variable (paths separated by os.pathsep), has a
  translation in each language (or in the chosen one).

``--fix`` rewrites the lang modules: sorted keys, duplicates resolved as Python
does at runtime (the last value wins), and the English language gets an identity
entry for keys made only of ASCII text. Keys that need a human translation are
reported and never guessed.

Usage:
    python manage.py audit_translations
    python manage.py audit_translations --lang pt-pt --format csv --output missing.csv
    python manage.py audit_translations --lang all --format json
    python manage.py audit_translations --fix

Environment: FRONTEND_SRC_ROOT=/var/www/dev/front/src:/var/www/lib/quasar_resaas
"""
import ast
import csv
import importlib.util
import json
import os
import re
from collections import Counter
from io import StringIO

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError

from django_resaas.saas.core.utils.translate import _fold, build_translations, normalize_code
from django_resaas.saas.models.language import Language

EN_DOCSTRING = "English is the canonical language: keys translate to themselves."
SKIP_DIRS = {"node_modules", "__pycache__", ".git", "dist", ".q-cache", "migrations", "tests"}
FRONT_TDC = re.compile(r"""\btdc\(\s*(['"`])((?:\\.|(?!\1).)*?)\1""")


def sort_key(text):
    # alphabetical ignoring case; ties (App / app) broken by the text, so the order is always the same
    return (text.casefold(), text)


def is_ascii(text):
    return all(ord(c) < 128 for c in text)


def is_english(code):
    return code.lower().replace("-", "").startswith("en")


def read_lang(path):
    """(docstring, [(key, value), ...] in file order, duplicate keys) of a lang module."""
    if not os.path.exists(path):
        return None, [], []
    tree = ast.parse(open(path, encoding="utf-8").read(), path)
    doc = ast.get_docstring(tree)
    entries, dupes, seen = [], [], set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "key_value" for t in node.targets):
            if not isinstance(node.value, ast.Dict):
                continue
            for k, v in zip(node.value.keys, node.value.values):
                if isinstance(k, ast.Constant) and isinstance(v, ast.Constant):
                    if k.value in seen:
                        dupes.append(k.value)
                    seen.add(k.value)
                    entries.append((k.value, v.value))
    return doc, entries, dupes


def write_lang(path, doc, mapping):
    lines = []
    if doc:
        lines += [f'"""{doc}"""', ""]
    lines.append("key_value = {")
    for key in sorted(mapping, key=sort_key):
        lines.append(f"    {json.dumps(key, ensure_ascii=False)}: {json.dumps(mapping[key], ensure_ascii=False)},")
    lines += ["}", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def used_in_python(app_path):
    """Literal texts passed to tdc() in an app's Python code (tests and migrations skipped)."""
    found = []
    for dirpath, dirnames, filenames in os.walk(app_path):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith(".py") or name.startswith("test_"):
                continue
            path = os.path.join(dirpath, name)
            try:
                tree = ast.parse(open(path, encoding="utf-8").read(), path)
            except (SyntaxError, UnicodeDecodeError, ValueError):
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                fname = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                if fname != "tdc":
                    continue
                is_translate = isinstance(func, ast.Attribute) and getattr(func.value, "id", "") == "Translate"
                index = 1 if is_translate else 0
                if len(node.args) > index and isinstance(node.args[index], ast.Constant) and isinstance(node.args[index].value, str):
                    found.append((node.args[index].value.strip(), f"{path}:{node.lineno}"))
    return found


def frontend_roots():
    """The frontend source folders from FRONTEND_SRC_ROOT (os.pathsep separated)."""
    raw = os.environ.get("FRONTEND_SRC_ROOT", "")
    roots = [r.strip() for r in raw.split(os.pathsep) if r.strip()]
    for root in roots:
        if not os.path.isdir(root):
            raise CommandError(f"FRONTEND_SRC_ROOT folder not found: {root}")
    return roots


def used_in_frontend(root):
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith((".js", ".vue", ".ts")) or ".spec." in name or ".test." in name:
                continue
            path = os.path.join(dirpath, name)
            text = open(path, encoding="utf-8", errors="ignore").read()
            for m in FRONT_TDC.finditer(text):
                key = m.group(2).replace("\\'", "'").replace('\\"', '"').strip()
                found.append((key, f"{path}:{text.count(chr(10), 0, m.start()) + 1}"))
    return found


class Command(BaseCommand):
    help = (
        "Audit the translations of the languages in the database: lang modules with the same keys and "
        "order, and the tdc() texts without a translation. Output: console (default), json or csv."
    )

    def add_arguments(self, parser):
        parser.add_argument("--fix", action="store_true", help="rewrite the lang modules (sorted, same keys)")
        parser.add_argument(
            "--lang", default="all",
            help="a language code of the Language table (for example pt-pt), or all (default)",
        )
        parser.add_argument("--format", choices=["console", "json", "csv"], default="console")
        parser.add_argument("--output", help="write the report to this file instead of stdout")
        parser.add_argument("-i", "--interactive", action="store_true", help="ask the options one by one")
        parser.add_argument(
            "--sync", action="store_true",
            help="create the Translation rows of the lang modules for the chosen languages; an existing "
                 "row that differs is kept (it may be an edit) unless --overwrite is given",
        )
        parser.add_argument("--overwrite", action="store_true", help="with --sync: replace the rows that differ")
        parser.add_argument(
            "--create-missing", action="store_true",
            help="create the empty lang module of each language of the Language table in every app that has "
                 "models or a lang package; an existing file is never touched",
        )

    def _ask(self, options, languages):
        """Ask the options on the terminal; the answers replace the matching arguments."""
        def ask(question, default=""):
            suffix = f" [{default}]" if default else ""
            try:
                answer = input(f"{question}{suffix}: ").strip()
            except EOFError:
                raise CommandError("interactive mode needs a terminal (no input available)")
            return answer or default

        def yes(question):
            return ask(f"{question} (s/N)", "n").lower() in ("s", "sim", "y", "yes")

        self.stdout.write("Audit translations - answer the questions (Enter keeps the default)\n")

        codes = [language.code for language in languages]
        self.stdout.write("Languages in the database:")
        for number, code in enumerate(codes, start=1):
            self.stdout.write(f"  {number}. {code}")
        self.stdout.write(f"  {len(codes) + 1}. all")
        choice = ask("Language number", str(len(codes) + 1))
        if choice.isdigit() and 1 <= int(choice) <= len(codes):
            options["lang"] = codes[int(choice) - 1]
        elif choice.isdigit() and int(choice) == len(codes) + 1 or choice == "all":
            options["lang"] = "all"
        else:
            raise CommandError(f"invalid choice {choice!r}")

        fmt = ask("Format (console/json/csv)", "console").lower()
        if fmt not in ("console", "json", "csv"):
            raise CommandError(f"invalid format {fmt!r}")
        options["format"] = fmt

        options["output"] = None
        if fmt != "console" and yes("Save to a file instead of printing?"):
            options["output"] = ask("File path", f"translation_audit.{fmt}")

        options["sync"] = yes("Sync the lang modules into the translations of the database (keeps existing edits)?")
        options["overwrite"] = False
        if options["sync"] and yes("Overwrite the database rows that differ from the lang modules?"):
            options["overwrite"] = True
        options["create_missing"] = yes("Create the missing lang files of each app for the languages of the database?")
        options["fix"] = yes("Rewrite the lang modules (--fix: sort keys, same keys, English identity)?")
        if options["fix"] and not yes("Confirm: the lang files of the apps will be rewritten. Continue?"):
            options["fix"] = False
            self.stdout.write("fix cancelled, only the report is produced")
        self.stdout.write("")
        return options

    def handle(self, *args, **options):
        languages = list(Language.objects.order_by("code"))
        if not languages:
            raise CommandError("there are no Language rows: load the languages first")
        if options["interactive"]:
            options = self._ask(options, languages)
        codes = [language.code for language in languages]
        wanted = options["lang"]
        if wanted != "all" and wanted not in codes:
            raise CommandError(f"unknown language {wanted!r}; the database has: {', '.join(codes)}")
        selected = languages if wanted == "all" else [l for l in languages if l.code == wanted]

        rows = []  # {"kind", "language", "key", "where"}
        created = []
        if options["create_missing"]:
            created = self._create_missing(languages)
            for path in created:
                rows.append({"kind": "created", "language": "", "key": f"created {path}", "where": ""})
        app_count = self._check_modules(languages, options["fix"], rows)

        if options["sync"]:
            from django_resaas.saas.core.services.translation_sync_service import TranslationSyncService

            for action, code, key, app_label in TranslationSyncService.sync_rows(selected, options["overwrite"]):
                rows.append({"kind": f"synced_{action}", "language": code, "key": key, "where": app_label})

        usage = []
        for app in apps.get_app_configs():
            usage.extend(used_in_python(app.path))
        for root in frontend_roots():
            usage.extend(used_in_frontend(root))
        usage = sorted(usage, key=lambda kv: sort_key(kv[0]))

        for language in selected:
            if is_english(language.code):
                continue  # English is the key itself: a text with no entry is shown as it is written
            known = set(_fold(build_translations(language.id, language.code)))
            seen = set()
            for key, where in usage:
                if key and key.lower() not in known and key not in seen:
                    seen.add(key)
                    rows.append({"kind": "missing", "language": language.code, "key": key, "where": where})

        self._write(rows, options, app_count, codes)
        problems = [r for r in rows if r["kind"] in ("inconsistency", "missing")]
        if problems:
            raise CommandError(f"{len(problems)} row(s) reported" + ("" if options["fix"] else " (run with --fix to normalise the lang modules)"))

    def _check_modules(self, languages, fix, rows):
        """Compare the lang modules of each app across the database languages."""
        app_count = 0
        for app in apps.get_app_configs():
            lang_dir = os.path.join(app.path, "lang")
            if not os.path.isdir(lang_dir):
                continue
            # module name per language code (pt-pt -> ptpt), only for languages in the database
            modules = {}
            for language in languages:
                name = normalize_code(language.code)
                modules[language.code] = os.path.join(lang_dir, f"{name}.py")
            present = {code: path for code, path in modules.items() if os.path.exists(path)}
            if not present:
                continue
            app_count += 1

            data = {code: read_lang(path) for code, path in present.items()}
            union = set()
            for doc, entries, _ in data.values():
                union.update(k for k, _ in entries)

            for code, (doc, entries, dupes) in data.items():
                keys = [k for k, _ in entries]
                for key in dupes:
                    rows.append({"kind": "inconsistency", "language": code, "key": f"duplicate key: {key}", "where": app.label})
                for key in sorted(union - set(keys), key=sort_key):
                    rows.append({"kind": "inconsistency", "language": code, "key": f"key missing: {key}", "where": app.label})
                if keys != sorted(set(keys), key=sort_key):
                    rows.append({"kind": "inconsistency", "language": code, "key": "keys are not in alphabetical order", "where": app.label})

            if fix:
                union_sorted = sorted(union, key=sort_key)
                for language in languages:
                    code = language.code
                    if code not in present and not is_english(code):
                        continue
                    path = modules[code]
                    doc, entries, _ = read_lang(path)
                    mapping = dict(entries)  # last value wins, as the dict literal does at runtime
                    if is_english(code):
                        for key in union_sorted:
                            if key not in mapping and is_ascii(key):
                                mapping[key] = key
                    if code not in present and not mapping:
                        continue
                    write_lang(path, doc or (EN_DOCSTRING if is_english(code) else None), mapping)
                # report what still needs a translation, after the rewrite
                rows[:] = [r for r in rows if not (r["kind"] == "inconsistency" and r["where"] == app.label)]
                for code, path in modules.items():
                    if not os.path.exists(path):
                        continue
                    _, entries, _ = read_lang(path)
                    have = {k for k, _ in entries}
                    for key in sorted(union - have, key=sort_key):
                        rows.append({"kind": "inconsistency", "language": code, "key": f"key needs a translation: {key}", "where": app.label})
        return app_count

    def _create_missing(self, languages):
        """Create the empty lang module of every language that has none yet.
        Only apps with models or a lang package count, and an existing file is never opened for writing."""
        created = []
        for app in apps.get_app_configs():
            if "site-packages" in app.path:
                continue
            lang_dir = os.path.join(app.path, "lang")
            has_models = os.path.exists(os.path.join(app.path, "models.py")) or os.path.isdir(os.path.join(app.path, "models"))
            if not has_models and not os.path.isdir(lang_dir):
                continue
            for language in languages:
                path = os.path.join(lang_dir, f"{normalize_code(language.code)}.py")
                if os.path.exists(path):
                    continue
                os.makedirs(lang_dir, exist_ok=True)
                init = os.path.join(lang_dir, "__init__.py")
                if not os.path.exists(init):
                    open(init, "w", encoding="utf-8").close()
                write_lang(path, EN_DOCSTRING if is_english(language.code) else None, {})
                created.append(path)
        return created

    def _write(self, rows, options, app_count, codes):
        fmt = options["format"]
        if fmt == "json":
            text = json.dumps({"apps": app_count, "languages": codes, "rows": rows}, ensure_ascii=False, indent=1)
        elif fmt == "csv":
            buf = StringIO()
            writer = csv.DictWriter(buf, fieldnames=["kind", "language", "key", "where"])
            writer.writeheader()
            writer.writerows(rows)
            text = buf.getvalue()
        else:
            counts = Counter(r["kind"] for r in rows)
            lines = [
                f"languages: {', '.join(codes)}",
                f"apps with lang modules: {app_count}",
                f"inconsistencies: {counts.get('inconsistency', 0)}",
                f"texts without a translation: {counts.get('missing', 0)}",
                f"lang files created: {counts.get('created', 0)}",
                f"translation rows: created {counts.get('synced_created', 0)}, updated {counts.get('synced_updated', 0)}, kept {counts.get('synced_kept', 0)}",
            ]
            for r in rows:
                if r["kind"].startswith("synced_"):
                    lines.append(f"~ {r['kind'][len('synced_'):]} [{r['language']}] {r['key']!r} ({r['where']})")
                elif r["kind"] == "created":
                    lines.append(f"+ created {r['key'][len('created '):]}")
                elif r["kind"] == "inconsistency":
                    lines.append(f"- [{r['language']}] {r['where']}: {r['key']}")
                else:
                    lines.append(f"- [{r['language']}] {r['key']!r} ({r['where']})")
            if not rows:
                lines.append("translation files are consistent")
            text = "\n".join(lines) + "\n"

        if options["output"]:
            with open(options["output"], "w", encoding="utf-8", newline="") as f:
                f.write(text)
            self.stdout.write(f"wrote {len(rows)} row(s) to {options['output']}")
        else:
            self.stdout.write(text, ending="")
