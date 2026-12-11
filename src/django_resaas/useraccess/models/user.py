from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)

from rest_framework_simplejwt.tokens import RefreshToken

from django_resaas.saas.core.base.models import TimeModel
from django_resaas.saas.core.base.plain_refs import plain_id_reference


# =========================================================
# USER MANAGER
# =========================================================


class UserManager(BaseUserManager):

    def create_user(
        self,
        username,
        email,
        password=None,
        mobile=None
    ):
        user = self.model(
            username=username,
            email=self.normalize_email(email),
            mobile=mobile
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(
        self,
        username,
        email,
        password=None
    ):
        if password is None:
            raise TypeError(
                'Password should not be none'
            )

        user = self.create_user(
            username=username,
            email=email,
            password=password
        )

        user.is_superuser = True
        user.is_verified_email = True
        user.is_staff = True
        user.is_active = True

        user.save(using=self._db)

        return user


# =========================================================
# AUTH PROVIDERS
# =========================================================


AUTH_PROVIDERS = (
    ('email', 'email'),
    ('facebook', 'facebook'),
    ('google', 'google'),
    ('twitter', 'twitter'),
    ('mobile', 'mobile'),
)


# =========================================================
# UPLOAD PATH
# =========================================================


def profile_image_path(instance, file_name):
    return f'images/users/{instance.id}/{file_name}'


# =========================================================
# USER
# =========================================================


class User(
    AbstractBaseUser,
    PermissionsMixin,
    TimeModel
):

    # =====================================================
    # REMOVE DEFAULT DJANGO GROUPS / PERMISSIONS
    # =====================================================

    groups = None
    user_permissions = None

    # =====================================================
    # PROFILE
    # =====================================================

    profile = models.ImageField(
        default='user.png',
        upload_to=profile_image_path,
        null=True,
        blank=True
    )

    username = models.CharField(
        max_length=255,
        unique=True
    )

    first_name = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    last_name = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    # =====================================================
    # CONTACT
    # =====================================================

    mobile = models.CharField(
        max_length=55,
        null=True,
        unique=True,
        blank=True,
        default=None
    )

    email = models.EmailField(
        max_length=255,
        null=True,
        unique=True,
        blank=True,
        default=None
    )

    # =====================================================
    # VERIFICATION
    # =====================================================

    is_verified_mobile = models.BooleanField(
        default=False
    )

    is_verified_email = models.BooleanField(
        default=False
    )

    counter = models.IntegerField(
        default=0
    )

    # When the user last CHOSE a password (own change, reset, first-login
    # change). None while the password is still a temporary one or unknown.
    password_changed_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False
    )

    # =====================================================
    # PERSONAL PREFERENCES
    #
    # Stored as plain ids, NOT foreign keys: language and the UI settings
    # live in apps above useraccess (saas, settings) and those apps point
    # back here (created_by), so a FK would make a migration cycle. The
    # property returns the object; the setter stores its id.
    #
    # NULL = inherit from the Entity, then the EntityType.
    # Priority: User > Entity > EntityType.
    # =====================================================

    language_id = models.UUIDField(null=True, blank=True, db_index=True,
                                   help_text='Personal language id. Empty = inherit from the entity.')
    theme_id = models.UUIDField(null=True, blank=True, db_index=True,
                                help_text='Personal theme id. Empty = inherit from the entity.')
    layout_settings_id = models.UUIDField(null=True, blank=True, db_index=True,
                                          help_text='Personal layout id. Empty = inherit from the entity.')
    typography_id = models.UUIDField(null=True, blank=True, db_index=True,
                                     help_text='Personal typography id. Empty = inherit from the entity.')
    animation_settings_id = models.UUIDField(null=True, blank=True, db_index=True,
                                             help_text='Personal animation id. Empty = inherit from the entity.')

    language = plain_id_reference('language_id', 'django_resaas.saas.models.language', 'Language')
    theme = plain_id_reference('theme_id', 'django_resaas.settings.models.theme', 'Theme')
    layout_settings = plain_id_reference('layout_settings_id', 'django_resaas.settings.models.layout_setting', 'LayoutSetting')
    typography = plain_id_reference('typography_id', 'django_resaas.settings.models.typography', 'Typography')
    animation_settings = plain_id_reference('animation_settings_id', 'django_resaas.settings.models.animation_setting', 'AnimationSetting')

    # =====================================================
    # STATUS
    # =====================================================

    is_active = models.BooleanField(
        default=True
    )

    is_staff = models.BooleanField(
        default=False
    )

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    USERNAME_FIELD = 'email'

    REQUIRED_FIELDS = [
        'username'
    ]

    objects = UserManager()

    # =====================================================
    # META
    # =====================================================

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        permissions = ()

    # =====================================================
    # RESAAS
    # =====================================================

    class RESAAS:
        endpoint = "django_resaas/users"

        label_field = 'username'

        crud = True

        routes = {
            'list': 'list_user',
            'view': 'view_user',
            'add': 'add_user',
            'change': 'change_user'
        }

        fields = {

            'profile': {
                'accept': '.png,.jpg,.jpeg,.webp',
                'max_size': 2 * 1024 * 1024,
                'multiple': False
            },

            # password/email/mobile can only ever be changed by their
            # own owner, never by another user editing this record -
            # already enforced server-side (UserSerializer: 'password'
            # isn't in Meta.fields at all; 'email'/'mobile' are
            # explicitly read_only there - changing them requires the
            # owner's own OTP-verified flow, data/user/views/
            # profile_contact_otp.py). Declaring it here too makes the
            # schema itself carry that truth, so every frontend
            # component renders these fields read_only generically
            # instead of a one-off per-page workaround.
            'password': {'read_only': True},
            'email': {'read_only': True},
            'mobile': {'read_only': True},

        }

    # =====================================================
    # SAVE
    # =====================================================

    def set_password(self, raw_password):
        super().set_password(raw_password)

        # any route that replaces the password (change/reset/OTP/admin) must
        # also destroy a recoverable TEMPORARY copy - done once the new hash is
        # saved, see save()
        self._password_replaced = True

    def save(self, *args, **kwargs):

        if self.email == '':
            self.email = None

        if self.mobile == '':
            self.mobile = None

        # The flag is consumed BEFORE saving: a post_save receiver (sync_user)
        # saves this same instance again while this save is still running, and
        # that nested save must not see - and act on - the same replacement.
        replaced = getattr(self, '_password_replaced', False)
        self._password_replaced = False

        # a password the user chose (not one being issued as temporary)
        if replaced and not getattr(self, '_temporary_password_issuing', False):
            from django.utils import timezone

            self.password_changed_at = timezone.now()

            fields = kwargs.get('update_fields')
            if fields is not None and 'password_changed_at' not in fields:
                kwargs['update_fields'] = [*fields, 'password_changed_at']

        creating = self._state.adding

        super().save(*args, **kwargs)

        if replaced:
            # the very first password of a new account is not a "change"
            self._password_change_is_creation = creating

            from django_resaas.saas.core.services import temporary_password_service
            temporary_password_service.discard_on_password_change(self)

    @property
    def must_change_password(self):
        """True while the password is a temporary one (or an expired one)."""
        return hasattr(self, 'temporary_password')

    # =====================================================
    # EFFECTIVE THEME
    #
    # User
    #   ↓
    # Entity
    #   ↓
    # EntityType
    # =====================================================

    def get_effective_theme(
        self,
        entity=None
    ):

        if self.theme:
            return self.theme

        if entity:

            if getattr(
                entity,
                'theme',
                None
            ):
                return entity.theme

            entity_type = getattr(
                entity,
                'entity_type',
                None
            )

            if (
                entity_type
                and getattr(
                    entity_type,
                    'theme',
                    None
                )
            ):
                return entity_type.theme

        return None

    # =====================================================
    # EFFECTIVE LANGUAGE
    #
    # User > Entity > EntityType > platform default (pt-pt).
    # =====================================================

    def get_effective_language(
        self,
        entity=None
    ):

        if self.language:
            return self.language

        if entity:

            if getattr(entity, 'language', None):
                return entity.language

            entity_type = getattr(entity, 'entity_type', None)

            if entity_type and getattr(entity_type, 'language', None):
                return entity_type.language

        from django_resaas.saas.core.services.language_service import LanguageService

        return LanguageService.platform_default()

    # =====================================================
    # EFFECTIVE LAYOUT
    # =====================================================

    def get_effective_layout(
        self,
        entity=None
    ):

        if self.layout_settings:
            return self.layout_settings

        if entity:

            if getattr(
                entity,
                'layout_settings',
                None
            ):
                return entity.layout_settings

            entity_type = getattr(
                entity,
                'entity_type',
                None
            )

            if (
                entity_type
                and getattr(
                    entity_type,
                    'layout_settings',
                    None
                )
            ):
                return entity_type.layout_settings

        return None

    # =====================================================
    # EFFECTIVE TYPOGRAPHY
    # =====================================================

    def get_effective_typography(
        self,
        entity=None
    ):

        if self.typography:
            return self.typography

        if entity:

            if getattr(
                entity,
                'typography',
                None
            ):
                return entity.typography

            entity_type = getattr(
                entity,
                'entity_type',
                None
            )

            if (
                entity_type
                and getattr(
                    entity_type,
                    'typography',
                    None
                )
            ):
                return entity_type.typography

        return None

    # =====================================================
    # EFFECTIVE ANIMATION
    # =====================================================

    def get_effective_animation(
        self,
        entity=None
    ):

        if self.animation_settings:
            return self.animation_settings

        if entity:

            if getattr(
                entity,
                'animation_settings',
                None
            ):
                return entity.animation_settings

            entity_type = getattr(
                entity,
                'entity_type',
                None
            )

            if (
                entity_type
                and getattr(
                    entity_type,
                    'animation_settings',
                    None
                )
            ):
                return entity_type.animation_settings

        return None

    # =====================================================
    # EFFECTIVE UI CONFIG
    # =====================================================

    def get_ui_config(
        self,
        entity=None
    ):

        theme = self.get_effective_theme(
            entity
        )

        layout = self.get_effective_layout(
            entity
        )

        typography = (
            self.get_effective_typography(
                entity
            )
        )

        animation = (
            self.get_effective_animation(
                entity
            )
        )

        return {

            'theme': (
                theme.to_dict()
                if (
                    theme
                    and hasattr(
                        theme,
                        'to_dict'
                    )
                )
                else None
            ),

            'layout': (
                layout.to_dict()
                if (
                    layout
                    and hasattr(
                        layout,
                        'to_dict'
                    )
                )
                else None
            ),

            'typography': (
                typography.to_dict()
                if (
                    typography
                    and hasattr(
                        typography,
                        'to_dict'
                    )
                )
                else None
            ),

            'animation': (
                animation.to_dict()
                if (
                    animation
                    and hasattr(
                        animation,
                        'to_dict'
                    )
                )
                else None
            )

        }

    # =====================================================
    # UI SOURCES
    #
    # Útil para o frontend saber de onde veio cada
    # configuração efectiva.
    # =====================================================

    def get_ui_sources(
        self,
        entity=None
    ):

        entity_type = (
            getattr(
                entity,
                'entity_type',
                None
            )
            if entity
            else None
        )

        def source(
            user_value,
            entity_field
        ):

            if user_value:
                return 'user'

            if (
                entity
                and getattr(
                    entity,
                    entity_field,
                    None
                )
            ):
                return 'entity'

            if (
                entity_type
                and getattr(
                    entity_type,
                    entity_field,
                    None
                )
            ):
                return 'entity_type'

            return None

        return {

            'theme': source(
                self.theme,
                'theme'
            ),

            'layout': source(
                self.layout_settings,
                'layout_settings'
            ),

            'typography': source(
                self.typography,
                'typography'
            ),

            'animation': source(
                self.animation_settings,
                'animation_settings'
            ),

            # None = the platform default (no level chose one)
            'language': source(
                self.language,
                'language'
            )

        }

    # =====================================================
    # COMPLETE UI
    # =====================================================

    def get_complete_ui_config(
        self,
        entity=None
    ):

        return {
            'config': self.get_ui_config(
                entity
            ),

            'sources': self.get_ui_sources(
                entity
            )
        }

    # =====================================================
    # TOKENS
    # =====================================================

    def tokens(self):

        refresh = RefreshToken.for_user(
            self
        )

        # the session id: the refresh token's own jti, carried on every access
        # token minted from it (simplejwt copies custom claims), so a request
        # can tell which session it belongs to
        refresh['sid'] = refresh['jti']

        return {
            'refresh': str(refresh),
            'access': str(
                refresh.access_token
            )
        }

    # =====================================================
    # STRING
    # =====================================================

    def __str__(self):

        return (
            self.username
            or self.email
            or str(self.pk)
        )