from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, ProfileView, LogoutView,
    GoogleLoginView, FacebookLoginView, LinkedInLoginView,
)

urlpatterns = [
    # Inscription et profil
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/',  ProfileView.as_view(),  name='profile'),
    path('logout/',   LogoutView.as_view(),   name='logout'),

    # Rafraîchissement du token : envoie {"refresh": "..."} → reçoit un nouveau access token
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),

    # OAuth
    path('auth/google/',   GoogleLoginView.as_view(),   name='google-login'),
    path('auth/facebook/', FacebookLoginView.as_view(), name='facebook-login'),
    path('auth/linkedin/', LinkedInLoginView.as_view(), name='linkedin-login'),
]