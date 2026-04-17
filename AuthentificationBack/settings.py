from pathlib import Path
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()  # charge toutes les variables du fichier .env

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Sécurité ──────────────────────────────────────────────────────────────
# La clé secrète vient du .env, jamais écrite en dur dans le code
SECRET_KEY = os.getenv('SECRET_KEY')

DEBUG = True  # mettre False en production

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Autorise uniquement ton front React en développement
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',   # Vite par défaut
    'http://localhost:5174',   # Vite si 5173 est occupé
    'http://localhost:3000',   # CRA
    'http://127.0.0.1:5173',
    'http://127.0.0.1:3000',
]

CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]


CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',   # Vite par défaut
    'http://localhost:5174',   # Vite si 5173 est occupé
    'http://localhost:3000',   # CRA
    'http://127.0.0.1:5173',
    'http://127.0.0.1:3000',
]

# Permet d'envoyer les cookies si nécessaire
CORS_ALLOW_CREDENTIALS = True

# ── Applications installées ───────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',           # requis par allauth pour gérer les domaines

    # REST Framework
    'rest_framework',                 # moteur d'API REST
    'rest_framework.authtoken',       # utilisé en interne par dj-rest-auth
    'rest_framework_simplejwt',       # génération et validation des JWT
    'rest_framework_simplejwt.token_blacklist',  # permet de révoquer les refresh tokens

    # Auth sociale
    'dj_rest_auth',                   # endpoints /login, /logout prêts à l'emploi
    'dj_rest_auth.registration',      # endpoint /register

    'allauth',                        # moteur OAuth
    'allauth.account',                # comptes locaux (email + password)
    'allauth.socialaccount',          # comptes sociaux (OAuth)
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.facebook',
    'allauth.socialaccount.providers.linkedin_oauth2',

    'accounts',                       # ton application
    'corsheaders',
]

SITE_ID = 1  # ID du site dans la table django_site (requis par allauth)

# ── Middleware ────────────────────────────────────────────────────────────
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # REQUIS sinon allauth lève une erreur

]

ROOT_URLCONF = 'AuthentificationBack.urls'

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

WSGI_APPLICATION = 'AuthentificationBack.wsgi.application'

# ── Base de données ───────────────────────────────────────────────────────
# DB_ENGINE dans .env = 'django.db.backends.postgresql' OU 'django.db.backends.mysql'
DATABASES = {
    'default': {
        'ENGINE':   os.getenv('DB_ENGINE', 'django.db.backends.postgresql'),
        'NAME':     os.getenv('DB_NAME'),
        'USER':     os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST':     os.getenv('DB_HOST', 'localhost'),
        'PORT':     os.getenv('DB_PORT', '5432'),
        # OPTIONS seulement utile pour MySQL (utf8mb4 = support des emojis)
        # Pour PostgreSQL, supprimer la clé OPTIONS ou la laisser vide
        # 'OPTIONS': {'charset': 'utf8mb4'},
    }
}

# ── Modèle utilisateur personnalisé ──────────────────────────────────────
# TRÈS IMPORTANT : doit être défini avant la première migration
# Django utilisera accounts.User au lieu du User par défaut
AUTH_USER_MODEL = 'accounts.User'

# ── Django REST Framework ─────────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        # Toutes les requêtes doivent avoir "Authorization: Bearer <token>"
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        # Toutes les routes sont protégées par défaut
        # Pour rendre une route publique : permission_classes = [AllowAny]
        'rest_framework.permissions.IsAuthenticated',
    ),
}

# ── SimpleJWT ─────────────────────────────────────────────────────────────
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':    timedelta(minutes=60),  # token d'accès valide 1h
    'REFRESH_TOKEN_LIFETIME':   timedelta(days=7),      # refresh token valide 7 jours
    'ROTATE_REFRESH_TOKENS':    True,   # à chaque refresh, un nouveau refresh token est émis
    'BLACKLIST_AFTER_ROTATION': True,   # l'ancien refresh token est mis en liste noire
    'AUTH_HEADER_TYPES':        ('Bearer',),
    'USER_ID_FIELD':            'id',
    'USER_ID_CLAIM':            'user_id',  # clé dans le payload du JWT qui contient l'ID
}

# ── dj-rest-auth ──────────────────────────────────────────────────────────
REST_AUTH = {
    'USE_JWT':              True,
    'JWT_AUTH_HTTPONLY':    False,
    'REGISTER_SERIALIZER':  'accounts.serializers.RegisterSerializer',
}

# ── allauth ───────────────────────────────────────────────────────────────
ACCOUNT_EMAIL_REQUIRED        = True
ACCOUNT_USERNAME_REQUIRED     = False   # identifiant = email (pas de username)
ACCOUNT_AUTHENTICATION_METHOD = 'email'
ACCOUNT_EMAIL_VERIFICATION    = 'none'  # passer à 'mandatory' en production

# ── allauth ───────────────────────────────────────────────────────────────
ACCOUNT_EMAIL_REQUIRED            = True
ACCOUNT_USERNAME_REQUIRED         = False
ACCOUNT_AUTHENTICATION_METHOD     = 'email'
ACCOUNT_EMAIL_VERIFICATION        = 'none'
ACCOUNT_USER_MODEL_USERNAME_FIELD = None   # ← clé qui corrige l'erreur
ACCOUNT_LOGIN_METHODS   = {'email'}                              # connexion par email uniquement
ACCOUNT_SIGNUP_FIELDS   = ['email*', 'password1*', 'password2*'] # champs requis à l'inscription
                                                                  # le * = champ obligatoire



# ── Providers OAuth ───────────────────────────────────────────────────────
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE':       ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'APP': {
            'client_id': os.getenv('GOOGLE_CLIENT_ID'),
            'secret':    os.getenv('GOOGLE_CLIENT_SECRET'),
            'key':       '',
        }
    },
    'facebook': {
        'METHOD': 'oauth2',
        'SCOPE':  ['email', 'public_profile'],
        'FIELDS': ['id', 'email', 'name', 'picture'],
        'APP': {
            'client_id': os.getenv('FACEBOOK_APP_ID'),
            'secret':    os.getenv('FACEBOOK_APP_SECRET'),
            'key':       '',
        }
    },
    'linkedin': {
        'SCOPE':          ['r_liteprofile', 'r_emailaddress'],
        'PROFILE_FIELDS': ['id', 'firstName', 'lastName', 'emailAddress'],
        'APP': {
            'client_id': os.getenv('LINKEDIN_CLIENT_ID'),
            'secret':    os.getenv('LINKEDIN_CLIENT_SECRET'),
            'key':       '',
        }
    },
}

# ── Validation des mots de passe ──────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ── Internationalisation ──────────────────────────────────────────────────
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE     = 'Indian/Antananarivo'  # fuseau horaire Madagascar
USE_I18N      = True
USE_TZ        = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'