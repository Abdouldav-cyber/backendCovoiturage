from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Ride(models.Model):
    """Modèle représentant un trajet de covoiturage."""
    
    STATUS_CHOICES = [
        ('scheduled', 'Planifié'),
        ('in_progress', 'En cours'),
        ('completed', 'Terminé'),
        ('cancelled', 'Annulé'),
    ]
    
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rides_as_driver',
        verbose_name="Conducteur"
    )
    
    # Informations de départ
    departure_city = models.CharField(max_length=100, verbose_name="Ville de départ")
    departure_address = models.CharField(max_length=255, verbose_name="Adresse de départ")
    departure_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    departure_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    
    # Informations d'arrivée
    arrival_city = models.CharField(max_length=100, verbose_name="Ville d'arrivée")
    arrival_address = models.CharField(max_length=255, verbose_name="Adresse d'arrivée")
    arrival_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    arrival_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    
    # Date et heure
    departure_datetime = models.DateTimeField(verbose_name="Date et heure de départ")
    estimated_arrival = models.DateTimeField(
        null=True, blank=True, verbose_name="Arrivée estimée"
    )
    
    # Places et prix
    available_seats = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(8)],
        verbose_name="Places disponibles"
    )
    price_per_seat = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix par place (FCFA)"
    )
    
    # Options
    allows_luggage = models.BooleanField(default=True, verbose_name="Bagages autorisés")
    allows_pets = models.BooleanField(default=False, verbose_name="Animaux autorisés")
    allows_smoking = models.BooleanField(default=False, verbose_name="Fumeurs autorisés")
    is_women_only = models.BooleanField(default=False, verbose_name="Femmes uniquement")
    
    # Description
    description = models.TextField(blank=True, max_length=1000, verbose_name="Description")
    
    # Statut
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='scheduled',
        verbose_name="Statut"
    )
    
    # Récurrence
    is_recurring = models.BooleanField(default=False, verbose_name="Trajet récurrent")
    recurring_days = models.CharField(
        max_length=50, blank=True,
        help_text="Jours de récurrence (ex: lun,mar,mer)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Trajet"
        verbose_name_plural = "Trajets"
        ordering = ['-departure_datetime']

    def __str__(self):
        return f"{self.departure_city} → {self.arrival_city} ({self.departure_datetime.strftime('%d/%m/%Y %H:%M')})"

    @property
    def booked_seats(self):
        """Retourne le nombre de places réservées."""
        return self.bookings.filter(status='confirmed').aggregate(
            total=models.Sum('seats_booked')
        )['total'] or 0

    @property
    def remaining_seats(self):
        """Retourne le nombre de places restantes."""
        return self.available_seats - self.booked_seats

    @property
    def is_full(self):
        """Vérifie si le trajet est complet."""
        return self.remaining_seats <= 0


class RideStop(models.Model):
    """Arrêts intermédiaires sur un trajet."""
    
    ride = models.ForeignKey(
        Ride, on_delete=models.CASCADE, related_name='stops',
        verbose_name="Trajet"
    )
    city = models.CharField(max_length=100, verbose_name="Ville")
    address = models.CharField(max_length=255, blank=True, verbose_name="Adresse")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    estimated_time = models.DateTimeField(null=True, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    price_from_start = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        verbose_name="Prix depuis le départ"
    )

    class Meta:
        verbose_name = "Arrêt"
        verbose_name_plural = "Arrêts"
        ordering = ['order']

    def __str__(self):
        return f"{self.city} (Trajet #{self.ride.id})"

