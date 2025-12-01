from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Modèle utilisateur personnalisé pour l'application de covoiturage."""
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Le numéro de téléphone doit être au format: '+999999999'. 15 chiffres max."
    )
    
    email = models.EmailField(unique=True, verbose_name="Email")
    phone_number = models.CharField(
        validators=[phone_regex], 
        max_length=17, 
        blank=True,
        verbose_name="Téléphone"
    )
    profile_picture = models.ImageField(
        upload_to='profiles/', 
        blank=True, 
        null=True,
        verbose_name="Photo de profil"
    )
    bio = models.TextField(blank=True, max_length=500, verbose_name="Biographie")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    
    # Informations conducteur
    is_driver = models.BooleanField(default=False, verbose_name="Est conducteur")
    car_model = models.CharField(max_length=100, blank=True, verbose_name="Modèle de voiture")
    car_color = models.CharField(max_length=50, blank=True, verbose_name="Couleur de voiture")
    license_plate = models.CharField(max_length=20, blank=True, verbose_name="Plaque d'immatriculation")
    
    # Statistiques
    total_rides_as_driver = models.PositiveIntegerField(default=0)
    total_rides_as_passenger = models.PositiveIntegerField(default=0)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    
    # Vérification
    is_verified = models.BooleanField(default=False, verbose_name="Compte vérifié")
    verified_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

