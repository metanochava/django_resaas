import django_resaas.documents.models.document
import django_resaas.saas.core.base.mixins.model.label_value
import uuid
from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("organizations", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
                    name="Document",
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
                        ("numero", models.CharField(max_length=100)),
                        ("data_emissao", models.DateField(blank=True, null=True)),
                        ("data_validade", models.DateField(blank=True, null=True)),
                        ("issued_by", models.CharField(blank=True, max_length=200, null=True)),
                        (
                            "arquivo",
                            models.FileField(
                                blank=True,
                                null=True,
                                upload_to=django_resaas.documents.models.document.document_path,
                            ),
                        ),
                        ("object_id", models.UUIDField()),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="DocumentFile",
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
                        (
                            "arquivo",
                            models.FileField(
                                max_length=500,
                                upload_to=django_resaas.documents.models.document.document_file_path,
                            ),
                        ),
                        ("name", models.CharField(blank=True, default="", max_length=255)),
                    ],
                    options={
                        "ordering": ["created_at"],
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="DocumentType",
                    fields=[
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
                        (
                            "id",
                            models.UUIDField(
                                default=uuid.uuid4,
                                editable=False,
                                primary_key=True,
                                serialize=False,
                            ),
                        ),
                        ("name", models.CharField(max_length=200)),
                        ("detalhes", models.CharField(max_length=200)),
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
                    name="File",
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
                        ("file", models.FileField(blank=True, null=True, upload_to="files")),
                        ("size", models.FloatField()),
                        (
                            "model",
                            models.CharField(
                                help_text="Name do model que originou o file",
                                max_length=100,
                                null=True,
                            ),
                        ),
                        (
                            "state",
                            models.IntegerField(
                                choices=[(0, "Inactivo"), (1, "Active")], default=1, null=True
                            ),
                        ),
                        (
                            "funcionalidade",
                            models.CharField(
                                choices=[
                                    ("File", "File"),
                                    ("Profile", "Profile"),
                                    ("Logo", "Logo"),
                                    ("Photo", "Photo"),
                                    ("Cover", "Cover"),
                                ],
                                default="File",
                                max_length=100,
                                null=True,
                            ),
                        ),
                        ("chamador", models.CharField(blank=True, max_length=100, null=True)),
                    ],
                    options={
                        "permissions": (),
                    },
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.AddField(
                    model_name="document",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="documents",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="document",
                    name="content_type",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="contenttypes.contenttype",
                    ),
                ),
        migrations.AddField(
                    model_name="document",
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
                    model_name="document",
                    name="entity",
                    field=models.ForeignKey(
                        blank=True,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="documents",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="document",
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
                    model_name="documentfile",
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
                    model_name="documentfile",
                    name="document",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="files",
                        to="documents.document",
                    ),
                ),
        migrations.AddField(
                    model_name="documentfile",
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
                    model_name="documenttype",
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
                    model_name="documenttype",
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
                    model_name="document",
                    name="tipo",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE, to="documents.documenttype"
                    ),
                ),
        migrations.AddField(
                    model_name="file",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="files",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="file",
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
                    model_name="file",
                    name="entity",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="files",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="file",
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
                    model_name="document",
                    constraint=models.UniqueConstraint(
                        fields=("entity", "tipo", "numero"),
                        name="unique_document_number_per_entity",
                    ),
                ),
    ]
