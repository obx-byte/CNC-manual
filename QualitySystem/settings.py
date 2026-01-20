"""Django settings for the QualitySystem project."""

import sys
from pathlib import Path

from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent


SECRET_KEY = config("SECRET_KEY", default="your-default-secret-key")



DEBUG = True

ALLOWED_HOSTS = ["*"]


INSTALLED_APPS = [
    "csp",
    "jazzmin",
    "django_crontab",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # "django_extensions",
    "Accounts",
    "Shopfloor",
    "rest_framework",
    "single_session",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "csp.middleware.CSPMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "Shopfloor.middleware.csp_nonce_middleware",
]

X_FRAME_OPTIONS = "SAMEORIGIN"


ROOT_URLCONF = "QualitySystem.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "Shopfloor.context_processors.user_role",
                "Shopfloor.context_processors.selected_project",
                "Shopfloor.context_processors.getIPofUser",
                "Shopfloor.context_processors.csp_nonce",
            ],
        },
    },
]


WSGI_APPLICATION = "QualitySystem.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True


STATIC_URL = "/static_files/"
STATIC_ROOT = f"{BASE_DIR}/static_files/"
MEDIA_URL = "/media/"
MEDIA_ROOT = f"{BASE_DIR}/media/"

SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_SAVE_EVERY_REQUEST = True

SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_IDLE_TIMEOUT = 14400

LOGOUT_REDIRECT_URL = "/"


CSRF_FAILURE_VIEW = "Shopfloor.views.settings.ExtraViews.csrf_failure"


SINGLE_USER_SESSION = False
LOGOUT_ALL_SESSIONS = True

DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

LOGOUT_REDIRECT_URL = "/"

CRONJOBS = [
    ("0 * * * *", "django.core.management.call_command", ["updatePCD"]),
    # ("0 * * * *", "django.core.management.call_command", ["automate"]),
]


JAZZMIN_UI_TWEAKS = {
    "navbar_fixed": True,
    "sidebar_fixed": True,
    "theme": "lumen",
    "brand_colour": "navbar-dark",
    "accent": "accent-lightblue",
    "navbar": "navbar-dark",
    "sidebar": "sidebar-dark-primary",
    "theme_switcher": True,
}
JAZZMIN_SETTINGS = {
    "site_title": "SFQA",
    "site_header": "Shop Floor Project",
    "site_brand": "SFQA",
    "welcome_sign": "Welcome to SFQA Admin",
    "site_logo": "External_files/images/LGB_Logo_top.png",
    "site_logo_classes": "img-circle",
    "custom_css": "External_files/css/jazzmin.css",
    "default_icon_parents": "fa-solid fa-bars-staggered",
    "default_icon_children": "fa-solid fa-bars-staggered",
    "topmenu_links": [
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
    ],
    "icons": {
        "auth": "fas fa-users",
        "yourapp.ModelName": "fas fa-cogs",
    },
}


CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "base-uri": ["'self'"],
        "connect-src": ["'self'"],
        "default-src": ["'self'"],
        "frame-src": ["'self'"],
        "img-src": ["'self'", "data:"],
        "object-src": ["'none'"],
        "script-src": ["'self'"],
        "style-src": ["'self'"],
    }
}

if not DEBUG:
    SECURE_HSTS_MAX_AGE = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Strict"
    CSRF_COOKIE_SECURE = True
    CSRF_COOKIE_HTTPONLY = True
    CSRF_COOKIE_SAMESITE = "Strict"
    SECURE_SSL_REDIRECT = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin"
    SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
    RL_KEY = "header:x-real-ip"
    X_XSS_PROTECTION = "1; mode=block"

    SECURE_CROSS_ORIGIN_RESOURCE_POLICY = "same-origin"
    SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
