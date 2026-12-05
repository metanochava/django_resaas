import django_resaas.saas.core.base.mixins.model.label_value
import uuid
from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("organizations", "0001_initial"),
        ("useraccess", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
                    name="Agreement",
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
                        ("number", models.CharField(blank=True, max_length=50, null=True)),
                        ("start_date", models.DateField()),
                        ("amount", models.DecimalField(decimal_places=2, max_digits=12)),
                        (
                            "status",
                            models.CharField(
                                choices=[("draft", "Draft"), ("active", "Active")],
                                default="draft",
                                max_length=20,
                            ),
                        ),
                    ],
                    options={
                        "ordering": ["-start_date"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Category",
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
                        ("name", models.CharField(max_length=150)),
                        ("code", models.CharField(blank=True, max_length=50)),
                        ("description", models.TextField(blank=True, null=True)),
                    ],
                    options={
                        "verbose_name_plural": "categories",
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Member",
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
                        ("code", models.CharField(blank=True, db_index=True, max_length=50)),
                        (
                            "kind",
                            models.CharField(
                                blank=True,
                                choices=[("staff", "Staff"), ("volunteer", "Volunteer")],
                                max_length=20,
                                null=True,
                            ),
                        ),
                        (
                            "work_email",
                            models.EmailField(blank=True, max_length=254, null=True),
                        ),
                        ("joined_on", models.DateField()),
                    ],
                    options={
                        "ordering": ["code"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Product",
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
                        ("name", models.CharField(max_length=150)),
                        ("sku", models.CharField(max_length=50)),
                        ("price", models.DecimalField(decimal_places=2, max_digits=10)),
                    ],
                    options={
                        "ordering": ["-created_at"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Rate",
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
                        ("name", models.CharField(max_length=150)),
                        ("code", models.CharField(max_length=50)),
                        (
                            "rate_type",
                            models.CharField(
                                choices=[("earning", "Earning"), ("deduction", "Deduction")],
                                max_length=25,
                            ),
                        ),
                        (
                            "calculation_type",
                            models.CharField(
                                choices=[("fixed", "Fixed"), ("percentage", "Percentage")],
                                default="fixed",
                                max_length=20,
                            ),
                        ),
                        (
                            "amount",
                            models.DecimalField(decimal_places=2, default=0, max_digits=12),
                        ),
                        (
                            "percentage",
                            models.DecimalField(decimal_places=2, default=0, max_digits=5),
                        ),
                        ("is_taxable", models.BooleanField(default=False)),
                        ("is_active", models.BooleanField(default=True)),
                    ],
                    options={
                        "abstract": False,
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="Visit",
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
                        ("date", models.DateField()),
                        ("check_in", models.DateTimeField(blank=True, null=True)),
                        ("check_out", models.DateTimeField(blank=True, null=True)),
                        (
                            "source",
                            models.CharField(
                                choices=[("manual", "Manual"), ("device", "Device")],
                                default="manual",
                                max_length=20,
                            ),
                        ),
                        ("minutes", models.IntegerField(default=0)),
                        (
                            "status",
                            models.CharField(
                                choices=[
                                    ("present", "Present"),
                                    ("late", "Late"),
                                    ("absent", "Absent"),
                                ],
                                default="present",
                                max_length=20,
                            ),
                        ),
                    ],
                    options={
                        "abstract": False,
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.AddField(
                    model_name="agreement",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="agreement",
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
                    model_name="agreement",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="agreement",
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
                    model_name="category",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="category",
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
                    model_name="category",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="category",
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
                    model_name="member",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="member",
                    name="category",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="members",
                        to="demo.category",
                    ),
                ),
        migrations.AddField(
                    model_name="member",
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
                    model_name="member",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="member",
                    name="manager",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="team",
                        to="demo.member",
                    ),
                ),
        migrations.AddField(
                    model_name="member",
                    name="person",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="demo_members",
                        to="useraccess.person",
                    ),
                ),
        migrations.AddField(
                    model_name="member",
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
                    model_name="agreement",
                    name="member",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="agreements",
                        to="demo.member",
                    ),
                ),
        migrations.AddField(
                    model_name="product",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="product",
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
                    model_name="product",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="product",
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
                    model_name="rate",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="rate",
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
                    model_name="rate",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="rate",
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
                    model_name="visit",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="visit",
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
                    model_name="visit",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="visit",
                    name="member",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="visits",
                        to="demo.member",
                    ),
                ),
        migrations.AddField(
                    model_name="visit",
                    name="updated_by",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
        migrations.AlterUniqueTogether(
                    name="agreement",
                    unique_together={("entity", "number")},
                ),
    ]
