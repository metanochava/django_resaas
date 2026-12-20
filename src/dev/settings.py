import os
from datetime import timedelta
from pathlib import Path
from corsheaders.defaults import default_headers

from django_resaas.saas.core.utils import get_cors_origins


if os.environ.get("DOCKER") != "YES":
    from dotenv import load_dotenv
    load_dotenv()

API = os.environ.get("START_API_URL")
# --------------------------
# BASE
# --------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ.get("SECRET_KEY", "django-insecure-dev-only-change-me")
# Key used to derive OTP secrets (registration + mobile password reset).
# Falls back to SECRET_KEY so it's never unset/crashing, but is
# independently overridable via env for real deployments.
OTP_KEY = os.environ.get("OTP_KEY", SECRET_KEY)
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
AUTH_USER_MODEL = 'useraccess.User'
DEBUG = int(os.environ.get("DEBUG", default=0))
TIME_ZONE = os.environ.get("TIME_ZONE", "UTC")
LANGUAGE_CODE = 'EN-US'




# --------------------------
# Aplicações
# --------------------------

MY_APPS = [
    'django_resaas.saas',
    'django_resaas.notifications',
    'django_resaas.documents',
    'django_resaas.reports',
    'django_resaas.organizations',
    'django_resaas.useraccess',
    'django_resaas.settings',
    'django_resaas.menu',
    'django_resaas.workflow',
    'django_resaas.money',
    "dev.demo",
]


    
INSTALLED_APPS = MY_APPS + [


    'django_resaas.saas.admin_config.ResaasAdminConfig',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',  # CORS

    # DRF
    'django_filters',
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'rest_framework.authtoken',  # só para validação de permissão
]

# --------------------------
# URLs e Hosts
# --------------------------
PORT = os.environ.get("PORT")
ALLOWED_HOSTS = [h for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h] or ["*"]
CORS_ORIGIN_ALLOW_ALL = False
# CORS_ALLOWED_ORIGINS = get_cors_origins()
CORS_ALLOW_HEADERS = list(default_headers) + [h for h in os.environ.get("CORS_ALLOW_HEADERS", "").split(",") if h]
CORS_ALLOWED_ORIGINS = [o for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if o]
CORS_ORIGIN_WHITELIST = CORS_ALLOWED_ORIGINS
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o]


# --------------------------
# Middleware
# --------------------------
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',


    'django_resaas.saas.core.middleware.file_access.FileAccessMiddleware',
    # 'django_resaas.saas.core.middleware.front_end.FrontEndMiddleware',
    'django_resaas.saas.core.middleware.tenant.TenantContextMiddleware',

]




ROOT_URLCONF = 'dev.urls'

# ASGI_APPLICATION = "mytech.asgi.application"
WSGI_APPLICATION = 'dev.wsgi.application'

# --------------------------
# Templates
# --------------------------
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# --------------------------
# Banco de dados
# --------------------------
DATABASES = {
    "default": {
        "ENGINE": 'django.db.backends.' + str(os.environ.get("SQL_ENGINE", "sqlite3")),
        "NAME": os.environ.get("SQL_DATABASE", BASE_DIR / "db.sqlite3"),
        "USER": os.environ.get("SQL_USER", "user"),
        "PASSWORD": os.environ.get("SQL_PASSWORD", "password"),
        "HOST": os.environ.get("SQL_HOST", "localhost"),
        "PORT": os.environ.get("SQL_PORT", "5432"),
    }
}


DJANGO_REST_AUTH = {
    'FILE_TOKEN': {
        'KEY': os.environ.get('URL_FILE_KEY'),
        'ENABLE_TEMPORARY': True,
        'TEMP_TTL': 300,
        'ENABLE_PERMANENT': True,
        # internal nginx location that sends the file after the token check
        'X_ACCEL_REDIRECT': os.environ.get('FILE_X_ACCEL_REDIRECT'),
    },
    'CACHE_TIME': os.environ.get('DJANGO_REST_AUTH_CACHE_TIME'),
    'FRONT_END': {
        'REQUIRE_CREDENTIALS':os.environ.get('DJANGO_REST_AUTH_REQUIRE_FRONT_END_CREDENTIALS'),
        'PUBLIC_URL': ['public'],
        'URL_RULES': {
            'admin': ['write'],
            'private': ['readwrite', 'write'],
            'public': ['read', 'readwrite', 'write'],
        }
    },
    'EMAIL_TEMPLATES': {
        'REGISTER_CONFIRM': 'emails/meu_confirmacao.html',
        'PASSWORD_RESET': 'emails/meu_reset.html',
        'GENERIC_RESET': 'emails/meu_generico.html',
    }
}

# --------------------------
# DRF e JWT
# --------------------------


REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
    'DEFAULT_PERMISSION_CLASSES': (),
    # RESAAS error contract: {"error": {code?, message, details}} (see CLAUDE.md, "ERRORS AND ALERTS")
    'EXCEPTION_HANDLER': 'django_resaas.saas.core.exceptions.handler.resaas_exception_handler',
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
    'NON_FIELD_ERRORS_KEY': 'error',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        # JWT only (Bearer). Basic (a password on any request: no login
        # throttle, no two-factor), Token (unused: no tokens issued) and
        # Session (an admin cookie authenticating the API) were removed.
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    )
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    # each refresh returns a new refresh token and blacklists the one used; a
    # rotated token used again ends its session family (session_service)
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

# --------------------------
# Password validation
# --------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',},
]

# --------------------------
# Internacionalização e Timezone
# --------------------------
USE_I18N = True
USE_TZ = True

# --------------------------
# Static & Media
# --------------------------
STATIC_URL = "/" + os.environ.get("STATIC_URL", "static") + "/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/" + os.environ.get("MEDIA_URL", "media") + "/"
MEDIA_ROOT = BASE_DIR / "mediafiles"



# --------------------------
# Email
# --------------------------
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND")
EMAIL_HOST = os.environ.get("EMAIL_HOST")
EMAIL_PORT = 465 if os.environ.get("EMAIL_USE_SSL") else 587
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", False)
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", False)
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER


# --------------------------
# Notifications (django_resaas.notifications)
# --------------------------
# Everything here is opt-in by construction: NOTIFICATIONS_ENABLED
# defaults to False, and even once True, nothing sends unless a
# NotificationRule (enabled=False by default) and a NotificationSettings
# row (every *_enabled flag defaults to False) both explicitly say so.
# See docs/django-resaas/features/notifications.md.
NOTIFICATIONS_ENABLED = bool(int(os.environ.get("NOTIFICATIONS_ENABLED", "0")))

NOTIFICATION_OUTBOX_BATCH_SIZE = int(os.environ.get("NOTIFICATION_OUTBOX_BATCH_SIZE", "100"))
OUTBOX_RETRY_BASE_SECONDS = int(os.environ.get("OUTBOX_RETRY_BASE_SECONDS", "30"))
OUTBOX_RETRY_MAX_SECONDS = int(os.environ.get("OUTBOX_RETRY_MAX_SECONDS", "3600"))
OUTBOX_MAX_ATTEMPTS = int(os.environ.get("OUTBOX_MAX_ATTEMPTS", "5"))
OUTBOX_DISPATCH_TIMEOUT = int(os.environ.get("OUTBOX_DISPATCH_TIMEOUT", "300"))
OUTBOX_PROCESSING_TIMEOUT = int(os.environ.get("OUTBOX_PROCESSING_TIMEOUT", "300"))
OUTBOX_RECOVERY_INTERVAL_SECONDS = int(os.environ.get("OUTBOX_RECOVERY_INTERVAL_SECONDS", "30"))
NOTIFICATION_OUTBOX_RETENTION_DAYS = int(os.environ.get("NOTIFICATION_OUTBOX_RETENTION_DAYS", "90"))
NOTIFICATION_ATTEMPT_RETENTION_DAYS = int(os.environ.get("NOTIFICATION_ATTEMPT_RETENTION_DAYS", "90"))

# Celery - optional dependency (pip install django_resaas[notifications]).
# Only used by django_resaas.notifications.tasks; nothing else in the
# framework depends on Celery being installed/configured.
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND")
CELERY_TASK_ALWAYS_EAGER = bool(int(os.environ.get("CELERY_TASK_ALWAYS_EAGER", "0")))

# SMS (Twilio) / WhatsApp (Meta Cloud API) credentials - env vars only,
# never stored in the database (spec section 19). See
# notifications/providers/sms.py and providers/whatsapp.py.
# TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN / TWILIO_FROM_NUMBER
# WHATSAPP_CLOUD_API_TOKEN / WHATSAPP_CLOUD_API_PHONE_NUMBER_ID / WHATSAPP_CLOUD_API_VERSION

# Google reviews on public sites (site/reviews/): Places API key, server side only
RESAAS_GOOGLE_PLACES_API_KEY = os.environ.get("GOOGLE_PLACES_API_KEY")

# the HttpOnly refresh cookie (core/services/refresh_cookie.py); the sites are
# set per test (RESAAS_REFRESH_COOKIE_SITES)
CORS_ALLOW_CREDENTIALS = True
