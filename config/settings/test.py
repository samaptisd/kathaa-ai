from .base import *

DEBUG = False
DB_ENGINE = "sqlite"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "test.sqlite3"}}
CHANNELS_IN_MEMORY = True
CELERY_TASK_ALWAYS_EAGER = True
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
RAZORPAY_MOCK = True
