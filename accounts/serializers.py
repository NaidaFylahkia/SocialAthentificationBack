from rest_framework import serializers
from django.contrib.auth import get_user_model

# get_user_model() retourne le modèle défini dans AUTH_USER_MODEL
# Toujours utiliser ça plutôt qu'importer User directement
User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Sérialise un utilisateur pour les réponses API (lecture seule)"""

    full_name    = serializers.SerializerMethodField()
    is_oauth_user = serializers.SerializerMethodField()

    class Meta:
        model  = User
        # Champs exposés dans l'API — le mot de passe n'est jamais inclus
        fields = ['id', 'email', 'first_name', 'last_name',
                  'full_name', 'avatar', 'is_oauth_user', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_is_oauth_user(self, obj):
        return obj.is_oauth_user


class RegisterSerializer(serializers.ModelSerializer):
    """Valide et crée un nouvel utilisateur via email + mot de passe"""

    # write_only=True → le mot de passe n'est jamais renvoyé dans les réponses
    password  = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)  # confirmation

    class Meta:
        model  = User
        fields = ['email', 'first_name', 'last_name', 'password', 'password2']

    def validate(self, data):
        # Vérifie que les deux mots de passe sont identiques
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')  # ne pas passer password2 au modèle
        # create_user hache automatiquement le mot de passe
        return User.objects.create_user(**validated_data)