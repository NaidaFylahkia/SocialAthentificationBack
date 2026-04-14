from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    """
    Manager personnalisé : remplace le manager Django par défaut.
    Nécessaire car on utilise l'email comme identifiant au lieu du username.
    """

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('L\'adresse email est obligatoire')
        # normalize_email met le domaine en minuscules : User@GMAIL.COM → User@gmail.com
        email = self.normalize_email(email)
        user  = self.model(email=email, **extra_fields)
        # set_password hache le mot de passe avec bcrypt avant de le stocker
        # Ne jamais stocker un mot de passe en clair !
        user.set_password(password)
        user.save(using=self._db)  # using=self._db = utilise la base configurée dans settings
        return user

    def create_superuser(self, email, password, **extra_fields):
        # Un superuser a accès à l'admin Django et a tous les droits
        extra_fields.setdefault('is_staff',     True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active',    True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Un superuser doit avoir is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Un superuser doit avoir is_superuser=True')

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Modèle utilisateur personnalisé.
    - AbstractBaseUser : fournit password, last_login, is_active
    - PermissionsMixin : fournit is_superuser, groups, user_permissions
    """

    # ── Champs principaux ─────────────────────────────────────────────────
    email      = models.EmailField(unique=True)          # identifiant de connexion
    first_name = models.CharField(max_length=100, blank=True)
    last_name  = models.CharField(max_length=100, blank=True)
    avatar     = models.URLField(max_length=500, blank=True)  # photo de profil (URL)

    # ── IDs OAuth ─────────────────────────────────────────────────────────
    # null=True  → colonne NULL autorisée en base de données
    # blank=True → champ non requis dans les formulaires Django
    # unique=True avec null=True → plusieurs NULL autorisés (comportement SQL standard)
    google_id   = models.CharField(max_length=255, null=True, blank=True, unique=True)
    facebook_id = models.CharField(max_length=255, null=True, blank=True, unique=True)
    linkedin_id = models.CharField(max_length=255, null=True, blank=True, unique=True)

    # ── Champs système Django ─────────────────────────────────────────────
    is_active  = models.BooleanField(default=True)   # False = compte désactivé
    is_staff   = models.BooleanField(default=False)  # True = accès à /admin/
    created_at = models.DateTimeField(auto_now_add=True)  # date de création (non modifiable)
    updated_at = models.DateTimeField(auto_now=True)      # mise à jour automatique

    # Lie ce modèle au manager personnalisé défini plus haut
    objects = UserManager()

    # Django utilise ce champ comme identifiant (à la place de username)
    USERNAME_FIELD = 'email'

    # Champs demandés par "python manage.py createsuperuser" (en plus de email+password)
    REQUIRED_FIELDS = []

    class Meta:
        db_table     = 'users'          # nom de la table en base de données
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-created_at']      # tri par défaut : plus récent en premier

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    @property
    def is_oauth_user(self):
        """Retourne True si l'utilisateur s'est connecté via un provider OAuth"""
        return bool(self.google_id or self.facebook_id or self.linkedin_id)