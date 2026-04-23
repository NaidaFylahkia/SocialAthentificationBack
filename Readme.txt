Ce projet utilise une configuration settings.py avancée pour supporter :

Authentification JWT
Authentification sociale (Google, Facebook, LinkedIn)
Frontend React (CORS)
Variables d'environnement (.env)
Utilisateur personnalisé

Voici les principales différences avec un settings.py Django classique :

1. Utilisation du fichier .env

Contrairement à Django classique, ce projet utilise dotenv pour sécuriser les variables sensibles :

from dotenv import load_dotenv
load_dotenv()

Cela permet de stocker dans .env :

SECRET_KEY=django-insecure-v1wsfq7y1lr_5ghd=327^^72=i%nl14v3bsnt9!qy1nw#uxprx

# Choisir UNE base (décommenter la bonne)

# PostgreSQL
DB_ENGINE=django.db.backends.postgresql
DB_NAME=allauth
DB_USER=postgres
DB_PASSWORD=*******
DB_HOST=localhost
DB_PORT=5432

# MySQL (commenter les 5 lignes PostgreSQL et décommenter celles-ci)
# DB_ENGINE=django.db.backends.mysql
# DB_NAME=allauth
# DB_USER=root
# DB_PASSWORD=""
# DB_HOST=localhost
# DB_PORT=3306

# Google → console.cloud.google.com
GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=xxx

# Facebook → developers.facebook.com
FACEBOOK_APP_ID=xxx
FACEBOOK_APP_SECRET=xxx

# LinkedIn → linkedin.com/developers
LINKEDIN_CLIENT_ID=xxx
LINKEDIN_CLIENT_SECRET=xxx



-------\\-----
env de front:
VITE_API_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=**********




Avantages :

Sécurité améliorée
Compatible production
Facile à configurer
2. Configuration CORS pour React

Ce projet utilise django-cors-headers pour autoriser React à communiquer avec Django.

Ajout dans settings.py :

CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://localhost:3000',
]

Et :

CORS_ALLOW_CREDENTIALS = True

Cela permet :

React → Django API
Gestion JWT
OAuth social login
3. CSRF pour React

Configuration supplémentaire pour éviter les erreurs CSRF :

CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',
    'http://localhost:3000',
]
4. Django REST Framework

Ajout de Django REST :

rest_framework

Configuration :

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

Cela permet :

API REST
Authentification JWT
Sécurité API
5. Authentification JWT

Configuration SimpleJWT :

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}

Permet :

Login sécurisé
Refresh token
Auth API moderne
6. Authentification sociale

Ajout des providers OAuth :

allauth.socialaccount.providers.google
allauth.socialaccount.providers.facebook
allauth.socialaccount.providers.linkedin_oauth2

Configuration :

SOCIALACCOUNT_PROVIDERS = {
    'google': {...},
    'facebook': {...},
    'linkedin': {...},
}

Permet :

Login Google
Login Facebook
Login LinkedIn
7. Utilisateur personnalisé

Ajout d'un modèle utilisateur personnalisé :

AUTH_USER_MODEL = 'accounts.User'

Avantages :

Ajouter des champs personnalisés
Email comme identifiant
Auth flexible
8. dj-rest-auth

Ajout :

dj_rest_auth

Permet :

login
register
logout
social login
9. Middleware supplémentaire

Ajout important :

corsheaders.middleware.CorsMiddleware
allauth.account.middleware.AccountMiddleware

Nécessaire pour :

React
OAuth
JWT








-----------------------------========------------------------
-----------------------------========------------------------
-----------------------------========------------------------


Pour avoir :
LINKEDIN_CLIENT_ID=*******
LINKEDIN_CLIENT_SECRET=*******

il faut créer un app avec linkedin(avant tout créer une page
ajouter dans "Authorized redirect URLs for your app" le callback dans la code views)


Activer : "Sign In with LinkedIn using OpenID Connect" dans products"
ajouter : Authorized redirect URLs for your app "http://localhost:5173/auth/linkedin/callback"




-----------------------------========------------------------
-----------------------------========------------------------
-----------------------------========------------------------
Pour avoir :
GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=xxx
Va sur 👉 https://console.cloud.google.com

🔥 1. CRÉER LE PROJET
Va ici :
👉 https://console.cloud.google.com/
En haut → Select project
Clique New Project
Donne un nom :
auth-react-django (exemple)
Clique Create
🔥 2. ACTIVER GOOGLE LOGIN

Dans ton projet :

Menu → APIs & Services
Clique Library
Cherche :

👉 Google Identity API (ou “Google People API”)

Clique → Enable
🔥 3. CONFIGURER OAuth Consent Screen (IMPORTANT)

Va dans :

👉 APIs & Services → OAuth consent screen

✔ Étape 1 : User Type

Choisis :

External (obligatoire pour test)
✔ Étape 2 : App info

Remplis :

App name : My Auth App
Email support : ton email
✔ Étape 3 : Developer contact
ton email
✔ Étape 4 : Scopes

Clique Add or Remove Scopes

Ajoute :

.../auth/userinfo.email
.../auth/userinfo.profile
✔ Étape 5 : Test users

Ajoute ton email Google ici

👉 sinon login bloqué

🔥 4. CRÉER LES CREDENTIALS (TRÈS IMPORTANT)

Va dans :

👉 APIs & Services → Credentials

Clique :

👉 Create Credentials → OAuth Client ID

Choisis :

👉 Application type : Web application

Configure :
✔ Authorized JavaScript origins
http://localhost:5173

✔ Authorized redirect URIs

👉 IMPORTANT (selon ton flow)

http://localhost:5173/auth/google/callback
