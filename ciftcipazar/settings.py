"""
Django settings for ciftcipazar project.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/6.0/ref/settings/
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# .env dosyası varsa oku (yoksa sorun değil, ortam değişkenleri zaten ayarlanmış olabilir).
load_dotenv(BASE_DIR / '.env')


def _ortam_degiskeni_bool(isim, varsayilan):
    deger = os.environ.get(isim)
    if deger is None:
        return varsayilan
    return deger.strip().lower() in ('1', 'true', 'evet', 'yes', 'on')


# SECURITY WARNING: keep the secret key used in production secret!
# .env dosyasında veya sunucu ortam değişkenlerinde DJANGO_SECRET_KEY tanımlanmazsa,
# sadece YEREL GELİŞTİRME için kullanılan zayıf bir varsayılan anahtara düşer.
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-SADECE-YEREL-GELISTIRME-ICIN-degistir-bunu-canliya-alirken',
)

# SECURITY WARNING: don't run with debug turned on in production!
# .env dosyasında DJANGO_DEBUG=False yapılmadığı sürece geliştirme modunda çalışır.
DEBUG = _ortam_degiskeni_bool('DJANGO_DEBUG', True)

ALLOWED_HOSTS = [
    h.strip() for h in os.environ.get(
        'DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver'
    ).split(',') if h.strip()
]


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'ilanlar',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ciftcipazar.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ciftcipazar.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'tr'

TIME_ZONE = 'Europe/Istanbul'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_URL = 'giris'
LOGIN_REDIRECT_URL = 'anasayfa'
LOGOUT_REDIRECT_URL = 'anasayfa'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ------------------------------------------------------------------
# E-posta Ayarları
# ------------------------------------------------------------------
# Varsayılan olarak e-postalar gerçekten gönderilmez, terminale yazdırılır
# (geliştirme için pratik). Canlıya alırken .env dosyasında gerçek bir SMTP
# sunucusu (Gmail, SendGrid, Mailgun vb.) tanımlamalısın, örnek:
#   DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
#   DJANGO_EMAIL_HOST=smtp.sendgrid.net
#   DJANGO_EMAIL_PORT=587
#   DJANGO_EMAIL_USE_TLS=True
#   DJANGO_EMAIL_HOST_USER=apikey
#   DJANGO_EMAIL_HOST_PASSWORD=...
EMAIL_BACKEND = os.environ.get(
    'DJANGO_EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend'
)
EMAIL_HOST = os.environ.get('DJANGO_EMAIL_HOST', '')
EMAIL_PORT = int(os.environ.get('DJANGO_EMAIL_PORT', '587'))
EMAIL_USE_TLS = _ortam_degiskeni_bool('DJANGO_EMAIL_USE_TLS', True)
EMAIL_HOST_USER = os.environ.get('DJANGO_EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('DJANGO_EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DJANGO_DEFAULT_FROM_EMAIL', 'Çiftçi Pazarı <bildirim@ciftcipazari.example>')


# ------------------------------------------------------------------
# Production Güvenlik Ayarları
# ------------------------------------------------------------------
# Bu bloktaki ayarlar SADECE DEBUG=False olduğunda (yani .env dosyasında
# DJANGO_DEBUG=False yazdığında) devreye girer. Bunlar, site HTTPS
# üzerinden (örn. Nginx/Caddy + Let's Encrypt sertifikası ile) sunuluyorsa
# anlamlıdır. Eğer siteyi henüz HTTPS olmadan (sadece http://) test
# ediyorsan ve DEBUG=False yaparsan, tarayıcı "secure" çerezleri
# göndermeyeceği için giriş yapamayabilirsin — önce HTTPS kurulumunu
# tamamla, sonra DEBUG=False yap.
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = 'same-origin'
    X_FRAME_OPTIONS = 'DENY'

# django-ratelimit: giriş ve üye olma formlarına karşı kaba kuvvet
# (brute-force) saldırılarını sınırlamak için kullanılır. Limit aşıldığında
# fırlatılan Ratelimited istisnası Django'nun 403 mekanizmasına düşer;
# özel sayfası ciftcipazar/urls.py içindeki handler403 ile tanımlanır.
