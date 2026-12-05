import django.db.models.deletion
import django_resaas.saas.core.base.mixins.model.label_value
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("contenttypes", "0002_remove_content_type_name"),
        ("django_resaas", "0001_initial"),
        ("organizations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
                    name="EntityTypeMobileTab",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Inactive",
                            ),
                        ),
                        ("label", models.CharField(max_length=40)),
                        ("icon", models.CharField(default="circle", max_length=60)),
                        (
                            "route",
                            models.CharField(
                                help_text="The route name, e.g. list_lesson", max_length=120
                            ),
                        ),
                        (
                            "permission",
                            models.CharField(
                                help_text="The codename needed, e.g. list_lesson",
                                max_length=120,
                            ),
                        ),
                        (
                            "app",
                            models.CharField(
                                help_text="The app label, e.g. pedagogica", max_length=80
                            ),
                        ),
                        ("order", models.PositiveSmallIntegerField(default=10)),
                        ("active", models.BooleanField(default=True)),
                    ],
                    options={
                        "verbose_name": "Entity type mobile tab",
                        "verbose_name_plural": "Entity type mobile tabs",
                        "ordering": ["order", "label"],
                        "abstract": False,
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Menu",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        ("code", models.CharField(max_length=80, unique=True)),
                        ("name", models.CharField(max_length=120)),
                        ("label", models.CharField(max_length=120)),
                        ("icon", models.CharField(blank=True, default="", max_length=80)),
                        ("description", models.TextField(blank=True, default="")),
                        ("order", models.IntegerField(default=0)),
                        (
                            "is_system",
                            models.BooleanField(
                                default=False, help_text="Internal menu of the framework."
                            ),
                        ),
                        ("is_direct_link", models.BooleanField(default=False)),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Active",
                                max_length=20,
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "Menu",
                        "verbose_name_plural": "Menus",
                        "ordering": ["order", "code"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="MenuItem",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        ("label", models.CharField(max_length=120)),
                        ("icon", models.CharField(blank=True, default="", max_length=80)),
                        ("order", models.IntegerField(default=0)),
                        (
                            "item_type",
                            models.CharField(
                                choices=[
                                    ("group", "Group"),
                                    ("resource", "Resource"),
                                    ("page", "Page"),
                                ],
                                default="page",
                                max_length=20,
                            ),
                        ),
                        (
                            "resource_action",
                            models.CharField(blank=True, default="", max_length=60),
                        ),
                        (
                            "route_name",
                            models.CharField(blank=True, default="", max_length=120),
                        ),
                        (
                            "add_route_name",
                            models.CharField(blank=True, default="", max_length=120),
                        ),
                        (
                            "permission_code",
                            models.CharField(blank=True, default="", max_length=120),
                        ),
                        (
                            "add_permission_code",
                            models.CharField(blank=True, default="", max_length=120),
                        ),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Active",
                                max_length=20,
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "Menu item",
                        "verbose_name_plural": "Menu items",
                        "ordering": ["order", "label"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="MenuItemModule",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Inactive",
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "Menu item module",
                        "verbose_name_plural": "Menu item modules",
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="MenuModule",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Inactive",
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "Menu module",
                        "verbose_name_plural": "Menu modules",
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="EntityMobileTab",
                    fields=[
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("deleted_at", models.DateTimeField(blank=True, null=True)),
                        (
                            "state",
                            models.CharField(
                                choices=[("Inactive", "Inactive"), ("Active", "Active")],
                                default="Inactive",
                            ),
                        ),
                        ("label", models.CharField(max_length=40)),
                        ("icon", models.CharField(default="circle", max_length=60)),
                        (
                            "route",
                            models.CharField(
                                help_text="The route name, e.g. list_lesson", max_length=120
                            ),
                        ),
                        (
                            "permission",
                            models.CharField(
                                help_text="The codename needed, e.g. list_lesson",
                                max_length=120,
                            ),
                        ),
                        (
                            "app",
                            models.CharField(
                                help_text="The app label, e.g. pedagogica", max_length=80
                            ),
                        ),
                        ("order", models.PositiveSmallIntegerField(default=10)),
                        ("active", models.BooleanField(default=True)),
                        (
                            "created_by",
                            models.ForeignKey(
                                blank=True,
                                null=True,
                                on_delete=django.db.models.deletion.SET_NULL,
                                related_name="%(class)s_created",
                                to=settings.AUTH_USER_MODEL,
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "Entity mobile tab",
                        "verbose_name_plural": "Entity mobile tabs",
                        "ordering": ["order", "label"],
                        "abstract": False,
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.AddField(
                    model_name="entitymobiletab",
                    name="entity",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="mobile_tabs",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="entitymobiletab",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="entitytypemobiletab",
                    name="created_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="entitytypemobiletab",
                    name="entity_type",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="mobile_tabs",
                        to="organizations.entitytype",
                    ),
                ),
        migrations.AddField(
                    model_name="entitytypemobiletab",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menu",
                    name="created_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menu",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menuitem",
                    name="content_type",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="menu_items",
                        to="contenttypes.contenttype",
                    ),
                ),
        migrations.AddField(
                    model_name="menuitem",
                    name="created_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menuitem",
                    name="menu",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="items",
                        to="menu.menu",
                    ),
                ),
        migrations.AddField(
                    model_name="menuitem",
                    name="parent",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="children",
                        to="menu.menuitem",
                    ),
                ),
        migrations.AddField(
                    model_name="menuitem",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menuitemmodule",
                    name="app",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="menu_item_modules",
                        to="django_resaas.app",
                    ),
                ),
        migrations.AddField(
                    model_name="menuitemmodule",
                    name="created_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menuitemmodule",
                    name="item",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="modules",
                        to="menu.menuitem",
                    ),
                ),
        migrations.AddField(
                    model_name="menuitemmodule",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menumodule",
                    name="app",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="menu_modules",
                        to="django_resaas.app",
                    ),
                ),
        migrations.AddField(
                    model_name="menumodule",
                    name="created_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddField(
                    model_name="menumodule",
                    name="menu",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="modules",
                        to="menu.menu",
                    ),
                ),
        migrations.AddField(
                    model_name="menumodule",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AddConstraint(
                    model_name="entitymobiletab",
                    constraint=models.UniqueConstraint(
                        fields=("entity", "route"), name="saas_entity_mobile_tab_route"
                    ),
                ),
        migrations.AddConstraint(
                    model_name="entitytypemobiletab",
                    constraint=models.UniqueConstraint(
                        fields=("entity_type", "route"), name="saas_et_mobile_tab_route"
                    ),
                ),
        migrations.AddIndex(
                    model_name="menuitem",
                    index=models.Index(
                        fields=["menu", "parent", "order"],
                        name="menu_menuit_menu_id_0aeef4_idx",
                    ),
                ),
        migrations.AlterUniqueTogether(
                    name="menuitemmodule",
                    unique_together={("item", "app")},
                ),
        migrations.AlterUniqueTogether(
                    name="menumodule",
                    unique_together={("menu", "app")},
                ),
    ]
