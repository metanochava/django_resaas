import django.utils.timezone
import django_resaas.saas.core.base.mixins.model.label_value
import uuid
from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("django_resaas", "0001_initial"),
        ("organizations", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
                    name="NotificationDeliveryAttempt",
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
                        ("attempt_number", models.PositiveIntegerField()),
                        ("provider", models.CharField(blank=True, max_length=50, null=True)),
                        ("started_at", models.DateTimeField(auto_now_add=True)),
                        ("finished_at", models.DateTimeField(blank=True, null=True)),
                        ("success", models.BooleanField(null=True)),
                        (
                            "provider_message_id",
                            models.CharField(blank=True, max_length=255, null=True),
                        ),
                        (
                            "provider_status",
                            models.CharField(blank=True, max_length=100, null=True),
                        ),
                        (
                            "error_type",
                            models.CharField(
                                blank=True,
                                choices=[
                                    ("temporary", "Temporary"),
                                    ("permanent", "Permanent"),
                                    ("configuration", "Configuration"),
                                ],
                                max_length=20,
                                null=True,
                            ),
                        ),
                        ("error_message", models.TextField(blank=True, null=True)),
                        ("metadata", models.JSONField(blank=True, default=dict)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationOutbox",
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
                        ("event", models.CharField(db_index=True, max_length=150)),
                        (
                            "channel",
                            models.CharField(
                                choices=[
                                    ("email", "Email"),
                                    ("sms", "SMS"),
                                    ("whatsapp", "WhatsApp"),
                                    ("push", "Push"),
                                ],
                                max_length=20,
                            ),
                        ),
                        (
                            "category",
                            models.CharField(
                                choices=[
                                    ("transactional", "Transactional"),
                                    ("security", "Security"),
                                    ("reminder", "Reminder"),
                                    ("system", "System"),
                                    ("marketing", "Marketing"),
                                ],
                                max_length=20,
                            ),
                        ),
                        (
                            "priority",
                            models.CharField(
                                choices=[
                                    ("low", "Low"),
                                    ("normal", "Normal"),
                                    ("high", "High"),
                                    ("critical", "Critical"),
                                ],
                                default="normal",
                                max_length=20,
                            ),
                        ),
                        ("recipient_type", models.CharField(max_length=100)),
                        ("recipient_identity", models.CharField(max_length=255)),
                        (
                            "recipient_reference",
                            models.CharField(blank=True, max_length=255, null=True),
                        ),
                        ("subject", models.CharField(blank=True, max_length=500, null=True)),
                        ("body", models.TextField()),
                        ("provider", models.CharField(blank=True, max_length=50, null=True)),
                        ("provider_metadata", models.JSONField(blank=True, default=dict)),
                        (
                            "status",
                            models.CharField(
                                choices=[
                                    ("pending", "Pending"),
                                    ("dispatching", "Dispatching"),
                                    ("queued", "Queued"),
                                    ("processing", "Processing"),
                                    ("retry", "Retry"),
                                    ("sent", "Sent"),
                                    ("failed", "Failed"),
                                    ("cancelled", "Cancelled"),
                                ],
                                db_index=True,
                                default="pending",
                                max_length=20,
                            ),
                        ),
                        ("idempotency_key", models.CharField(max_length=255, unique=True)),
                        (
                            "deduplication_key",
                            models.CharField(
                                blank=True, db_index=True, max_length=255, null=True
                            ),
                        ),
                        (
                            "scheduled_at",
                            models.DateTimeField(
                                db_index=True, default=django.utils.timezone.now
                            ),
                        ),
                        ("queued_at", models.DateTimeField(blank=True, null=True)),
                        ("dispatching_at", models.DateTimeField(blank=True, null=True)),
                        ("processing_at", models.DateTimeField(blank=True, null=True)),
                        ("sent_at", models.DateTimeField(blank=True, null=True)),
                        ("failed_at", models.DateTimeField(blank=True, null=True)),
                        (
                            "next_retry_at",
                            models.DateTimeField(blank=True, db_index=True, null=True),
                        ),
                        ("attempts", models.PositiveIntegerField(default=0)),
                        ("max_attempts", models.PositiveIntegerField(default=5)),
                        ("last_error", models.TextField(blank=True, null=True)),
                        ("metadata", models.JSONField(blank=True, default=dict)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationPreference",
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
                        ("recipient_type", models.CharField(max_length=100)),
                        ("recipient_key", models.CharField(db_index=True, max_length=255)),
                        (
                            "channel",
                            models.CharField(
                                choices=[
                                    ("email", "Email"),
                                    ("sms", "SMS"),
                                    ("whatsapp", "WhatsApp"),
                                    ("push", "Push"),
                                ],
                                max_length=20,
                            ),
                        ),
                        (
                            "category",
                            models.CharField(
                                choices=[
                                    ("transactional", "Transactional"),
                                    ("security", "Security"),
                                    ("reminder", "Reminder"),
                                    ("system", "System"),
                                    ("marketing", "Marketing"),
                                ],
                                max_length=20,
                            ),
                        ),
                        ("enabled", models.BooleanField(default=True)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationProviderCredential",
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
                            "channel",
                            models.CharField(
                                choices=[
                                    ("email", "Email"),
                                    ("sms", "SMS"),
                                    ("whatsapp", "WhatsApp"),
                                    ("push", "Push"),
                                ],
                                max_length=20,
                            ),
                        ),
                        ("provider_name", models.CharField(max_length=50)),
                        ("encrypted_config", models.TextField()),
                        ("is_active", models.BooleanField(default=True)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationRule",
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
                        ("event", models.CharField(db_index=True, max_length=150)),
                        ("module", models.CharField(max_length=100)),
                        (
                            "channel",
                            models.CharField(
                                choices=[
                                    ("email", "Email"),
                                    ("sms", "SMS"),
                                    ("whatsapp", "WhatsApp"),
                                    ("push", "Push"),
                                ],
                                max_length=20,
                            ),
                        ),
                        (
                            "category",
                            models.CharField(
                                choices=[
                                    ("transactional", "Transactional"),
                                    ("security", "Security"),
                                    ("reminder", "Reminder"),
                                    ("system", "System"),
                                    ("marketing", "Marketing"),
                                ],
                                default="transactional",
                                max_length=20,
                            ),
                        ),
                        (
                            "priority",
                            models.CharField(
                                choices=[
                                    ("low", "Low"),
                                    ("normal", "Normal"),
                                    ("high", "High"),
                                    ("critical", "Critical"),
                                ],
                                default="normal",
                                max_length=20,
                            ),
                        ),
                        ("enabled", models.BooleanField(default=False)),
                        ("recipient_strategy", models.CharField(max_length=50)),
                        ("recipient_config", models.JSONField(blank=True, default=dict)),
                        ("conditions", models.JSONField(blank=True, default=dict)),
                        ("provider", models.CharField(blank=True, max_length=50, null=True)),
                        (
                            "fallback_channel",
                            models.CharField(
                                blank=True,
                                choices=[
                                    ("email", "Email"),
                                    ("sms", "SMS"),
                                    ("whatsapp", "WhatsApp"),
                                    ("push", "Push"),
                                ],
                                default=None,
                                max_length=20,
                                null=True,
                            ),
                        ),
                        ("metadata", models.JSONField(blank=True, default=dict)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationSettings",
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
                        ("email_enabled", models.BooleanField(default=False)),
                        ("sms_enabled", models.BooleanField(default=False)),
                        ("whatsapp_enabled", models.BooleanField(default=False)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.CreateModel(
                    name="NotificationTemplate",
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
                        ("subject", models.CharField(blank=True, max_length=500, null=True)),
                        ("body", models.TextField()),
                        ("enabled", models.BooleanField(default=True)),
                        ("provider_metadata", models.JSONField(blank=True, default=dict)),
                    ],
                    bases=(
                        django_resaas.saas.core.base.mixins.model.label_value.LabelValueMixin,
                        models.Model,
                    ),
                ),
        migrations.AddField(
                    model_name="notificationdeliveryattempt",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationdeliveryattempt",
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
                    model_name="notificationdeliveryattempt",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationdeliveryattempt",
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
                    model_name="notificationoutbox",
                    name="branch",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_branch",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationoutbox",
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
                    model_name="notificationoutbox",
                    name="entity",
                    field=models.ForeignKey(
                        editable=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="%(class)s_entity",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationoutbox",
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
                    model_name="notificationdeliveryattempt",
                    name="outbox",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="delivery_attempts",
                        to="notifications.notificationoutbox",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationpreference",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_preferences",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationpreference",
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
                    model_name="notificationpreference",
                    name="entity",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_preferences",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationpreference",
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
                    model_name="notificationprovidercredential",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_provider_credentials",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationprovidercredential",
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
                    model_name="notificationprovidercredential",
                    name="entity",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_provider_credentials",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationprovidercredential",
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
                    model_name="notificationrule",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_rules",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationrule",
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
                    model_name="notificationrule",
                    name="entity",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_rules",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationrule",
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
                    model_name="notificationoutbox",
                    name="rule",
                    field=models.ForeignKey(
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="outbox_entries",
                        to="notifications.notificationrule",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationsettings",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_settings",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationsettings",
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
                    model_name="notificationsettings",
                    name="default_language",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="django_resaas.language",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationsettings",
                    name="entity",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_settings",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationsettings",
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
                    model_name="notificationtemplate",
                    name="branch",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_templates",
                        to="organizations.branch",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationtemplate",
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
                    model_name="notificationtemplate",
                    name="entity",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="notification_templates",
                        to="organizations.entity",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationtemplate",
                    name="language",
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="django_resaas.language",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationtemplate",
                    name="rule",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="templates",
                        to="notifications.notificationrule",
                    ),
                ),
        migrations.AddField(
                    model_name="notificationtemplate",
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
                    model_name="notificationdeliveryattempt",
                    constraint=models.UniqueConstraint(
                        fields=("outbox", "attempt_number"),
                        name="unique_notification_delivery_attempt",
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationpreference",
                    constraint=models.UniqueConstraint(
                        fields=(
                            "entity",
                            "recipient_type",
                            "recipient_key",
                            "channel",
                            "category",
                        ),
                        name="unique_notification_preference",
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationprovidercredential",
                    constraint=models.UniqueConstraint(
                        fields=("entity", "branch", "channel"),
                        name="unique_notification_provider_credential_entity_branch_channel",
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationprovidercredential",
                    constraint=models.UniqueConstraint(
                        condition=models.Q(("entity__isnull", True)),
                        fields=("channel",),
                        name="unique_notification_provider_credential_platform_channel",
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationprovidercredential",
                    constraint=models.CheckConstraint(
                        condition=models.Q(
                            ("entity__isnull", False), ("branch__isnull", True), _connector="OR"
                        ),
                        name="notification_provider_credential_branch_needs_entity",
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationrule",
                    index=models.Index(
                        fields=["entity", "event", "channel"],
                        name="notificatio_entity__dcf77a_idx",
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationrule",
                    index=models.Index(fields=["module"], name="notificatio_module_008a03_idx"),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["status", "scheduled_at"], name="notificatio_status_31b640_idx"
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["status", "next_retry_at"], name="notificatio_status_000e0a_idx"
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["entity", "status"], name="notificatio_entity__d05688_idx"
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["channel"], name="notificatio_channel_cf5399_idx"
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["provider"], name="notificatio_provide_58c4a1_idx"
                    ),
                ),
        migrations.AddIndex(
                    model_name="notificationoutbox",
                    index=models.Index(
                        fields=["created_at"], name="notificatio_created_85a087_idx"
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationsettings",
                    constraint=models.UniqueConstraint(
                        fields=("entity", "branch"),
                        name="unique_notification_settings_entity_branch",
                    ),
                ),
        migrations.AddConstraint(
                    model_name="notificationtemplate",
                    constraint=models.UniqueConstraint(
                        fields=("rule", "language"),
                        name="unique_notification_template_rule_language",
                    ),
                ),
    ]
