from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-_%15e8*n7o$^n7be$tv280ilr5kmccl!8(ru^zjj(%6hfa0py7"

DEBUG = True

ALLOWED_HOSTS = ["*"]

# ─── Приложения ────────────────────────────────────────────────────────────

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # ── Наше приложение ───────────────────────────────────────────────────
    "shop.apps.ShopConfig",
    # ── django-debug-toolbar ──────────────────────────────────────────────
    "debug_toolbar",
]

# ─── Middleware ────────────────────────────────────────────────────────────

MIDDLEWARE = [
    # debug_toolbar должен быть как можно раньше
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "core.urls"

# ─── Шаблоны ───────────────────────────────────────────────────────────────

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "core.wsgi.application"

# ─── База данных ───────────────────────────────────────────────────────────

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# ─── Валидаторы паролей ────────────────────────────────────────────────────
# Отключены для удобства разработки

AUTH_PASSWORD_VALIDATORS = []

# ─── Локализация ───────────────────────────────────────────────────────────

LANGUAGE_CODE = "ru-RU"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

# ─── Статика ───────────────────────────────────────────────────────────────

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# ─── Медиа-файлы (загруженные изображения) ─────────────────────────────────

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ─── Прочее ────────────────────────────────────────────────────────────────

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ─── django-debug-toolbar ──────────────────────────────────────────────────
# Показывает панель только для запросов с этих IP

INTERNAL_IPS = [
    "127.0.0.1",
]
