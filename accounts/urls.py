from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, ProfileView, LogoutView,
    GoogleLoginView, FacebookLoginView,
    LinkedInLoginView, LinkedInInitView,
)

urlpatterns = [
    path('register/',      RegisterView.as_view(),     name='register'),
    path('profile/',       ProfileView.as_view(),      name='profile'),
    path('logout/',        LogoutView.as_view(),       name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),

    path('auth/google/',        GoogleLoginView.as_view(),  name='google-login'),
    path('auth/facebook/',      FacebookLoginView.as_view(), name='facebook-login'),
    path('auth/linkedin/init/', LinkedInInitView.as_view(),  name='linkedin-init'),  # ← AVANT
    path('auth/linkedin/',      LinkedInLoginView.as_view(), name='linkedin-login'), # ← APRÈS
]