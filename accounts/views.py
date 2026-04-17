from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from allauth.socialaccount.providers.google.views   import GoogleOAuth2Adapter
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
from allauth.socialaccount.providers.linkedin_oauth2.views import LinkedInOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client  import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView
from django.shortcuts import redirect
import os

from .serializers import UserSerializer, RegisterSerializer


def get_tokens_for_user(user):
    """
    Génère une paire access + refresh token pour un utilisateur.
    Appelée après connexion réussie (locale ou OAuth).
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }


class RegisterView(APIView):
    """Inscription avec email + mot de passe"""
    permission_classes = [AllowAny]  # route publique, pas besoin d'être connecté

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
    """Retourne le profil de l'utilisateur connecté"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # request.user est automatiquement rempli par JWTAuthentication
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        # Mise à jour partielle : partial=True = champs optionnels
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Révoque le refresh token (blacklist)"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data['refresh'])
            # blacklist() ajoute ce token à la table token_blacklist_blacklistedtoken
            # Il ne pourra plus jamais être utilisé même s'il n'est pas encore expiré
            token.blacklist()
            return Response({'message': 'Déconnexion réussie'})
        except Exception:
            return Response({'error': 'Token invalide ou déjà révoqué'},
                            status=status.HTTP_400_BAD_REQUEST)


# ── Connexions OAuth ──────────────────────────────────────────────────────
# SocialLoginView reçoit le token du provider envoyé par le front-end,
# vérifie l'identité auprès du provider, crée ou retrouve l'utilisateur en DB,
# puis renvoie un JWT Django.

class GoogleLoginView(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    client_class  = OAuth2Client
    # ← retire callback_url, inutile en mode access_token

    def post(self, request, *args, **kwargs):
        print(">>> BODY REÇU :", request.data)
        return super().post(request, *args, **kwargs)


class FacebookLoginView(SocialLoginView):
    adapter_class = FacebookOAuth2Adapter
    client_class  = OAuth2Client
    callback_url  = 'http://localhost:3000/auth/facebook/callback'


class LinkedInInitView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        client_id = os.getenv("LINKEDIN_CLIENT_ID")
        callback_url = "http://localhost:5173/auth/linkedin/callback"
        scope = "openid profile email"  # ← nouveaux scopes, PAS r_liteprofile

        linkedin_auth_url = (
            f"https://www.linkedin.com/oauth/v2/authorization"
            f"?response_type=code"
            f"&client_id={client_id}"
            f"&redirect_uri={callback_url}"
            f"&scope={scope}"
        )
        return redirect(linkedin_auth_url)


class LinkedInLoginView(SocialLoginView):
    adapter_class = LinkedInOAuth2Adapter
    client_class  = OAuth2Client
    callback_url  = 'http://localhost:5173/auth/linkedin/callback' 