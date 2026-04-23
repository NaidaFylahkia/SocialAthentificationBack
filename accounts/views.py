from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from allauth.socialaccount.providers.google.views   import GoogleOAuth2Adapter
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client  import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView
from django.shortcuts import redirect
from urllib.parse import urlencode
import os, requests

from .serializers import UserSerializer, RegisterSerializer
from django.contrib.auth import get_user_model

User = get_user_model()


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user   = serializer.save()
            tokens = get_tokens_for_user(user)
            return Response({
                'user':   UserSerializer(user).data,
                'tokens': tokens,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data['refresh'])
            token.blacklist()
            return Response({'message': 'Déconnexion réussie'})
        except Exception:
            return Response({'error': 'Token invalide ou déjà révoqué'},
                            status=status.HTTP_400_BAD_REQUEST)


class GoogleLoginView(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    client_class  = OAuth2Client

    def post(self, request, *args, **kwargs):
        print(">>> BODY REÇU :", request.data)
        return super().post(request, *args, **kwargs)


class FacebookLoginView(SocialLoginView):
    adapter_class = FacebookOAuth2Adapter
    client_class  = OAuth2Client
    callback_url  = 'http://localhost:5173/auth/facebook/callback'


class LinkedInInitView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        params = urlencode({
            "response_type": "code",
            "client_id":     os.getenv("LINKEDIN_CLIENT_ID"),
            "redirect_uri":  "http://localhost:5173/auth/linkedin/callback",
            "scope":         "openid profile email",
        })
        return redirect(f"https://www.linkedin.com/oauth/v2/authorization?{params}")


class LinkedInLoginView(APIView):
    """
    Échange le code LinkedIn contre un access token,
    récupère le profil via OpenID Connect,
    crée ou retrouve l'utilisateur, renvoie un JWT Django.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        code = request.data.get("code")
        if not code:
            return Response({"error": "Code manquant"},
                            status=status.HTTP_400_BAD_REQUEST)

        # ── 1. Échanger le code contre un access token ──────────────────
        token_res = requests.post(
            "https://www.linkedin.com/oauth/v2/accessToken",
            data={
                "grant_type":    "authorization_code",
                "code":          code,
                "redirect_uri":  "http://localhost:5173/auth/linkedin/callback",
                "client_id":     os.getenv("LINKEDIN_CLIENT_ID"),
                "client_secret": os.getenv("LINKEDIN_CLIENT_SECRET"),
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )

        if token_res.status_code != 200:
            print("LinkedIn token error:", token_res.text)
            return Response({"error": "Impossible d'obtenir le token LinkedIn"},
                            status=status.HTTP_400_BAD_REQUEST)

        access_token = token_res.json().get("access_token")

        # ── 2. Récupérer le profil via OpenID Connect userinfo ──────────
        userinfo_res = requests.get(
            "https://api.linkedin.com/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10,
        )

        if userinfo_res.status_code != 200:
            print("LinkedIn userinfo error:", userinfo_res.text)
            return Response({"error": "Impossible de récupérer le profil LinkedIn"},
                            status=status.HTTP_400_BAD_REQUEST)

        userinfo = userinfo_res.json()
        print(">>> LinkedIn userinfo:", userinfo)

        email      = userinfo.get("email")
        first_name = userinfo.get("given_name", "")
        last_name  = userinfo.get("family_name", "")

        if not email:
            return Response({"error": "Email non fourni par LinkedIn"},
                            status=status.HTTP_400_BAD_REQUEST)

        # ── 3. Créer ou retrouver l'utilisateur ────────────────────────
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "first_name": first_name,
                "last_name":  last_name,
                "username":   email,  # retirer si votre modèle n'a pas de username
            }
        )

        if not created:
            # Mettre à jour le nom si déjà existant
            user.first_name = first_name
            user.last_name  = last_name
            user.save()

        # ── 4. Générer et renvoyer un JWT Django ───────────────────────
        tokens = get_tokens_for_user(user)
        return Response({
            "user":   UserSerializer(user).data,
            "tokens": tokens,
        }, status=status.HTTP_200_OK)