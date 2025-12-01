from django.db import models
from django.conf import settings
from apps.rides.models import Ride


class Booking(models.Model):
    """Modèle représentant une réservation de trajet."""
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('cancelled', 'Annulée'),
        ('completed', 'Terminée'),
        ('rejected', 'Refusée'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('paid', 'Payé'),
        ('refunded', 'Remboursé'),
    ]
    
    ride = models.ForeignKey(
        Ride, on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name="Trajet"
    )
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings_as_passenger',
        verbose_name="Passager"
    )
    
    seats_booked = models.PositiveSmallIntegerField(
        default=1, verbose_name="Places réservées"
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name="Prix total (FCFA)"
    )
    
    # Points de ramassage/dépose
    pickup_location = models.CharField(
        max_length=255, blank=True,
        verbose_name="Point de ramassage"
    )
    dropoff_location = models.CharField(
        max_length=255, blank=True,
        verbose_name="Point de dépose"
    )
    
    # Statut
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES,
        default='pending', verbose_name="Statut"
    )
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES,
        default='pending', verbose_name="Statut paiement"
    )
    
    # Message au conducteur
    message = models.TextField(
        blank=True, max_length=500,
        verbose_name="Message au conducteur"
    )
    
    # Réponse du conducteur
    driver_response = models.TextField(
        blank=True, max_length=500,
        verbose_name="Réponse du conducteur"
    )
    
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-created_at']
        unique_together = ['ride', 'passenger']

    def __str__(self):
        return f"Réservation #{self.id} - {self.passenger.email} sur {self.ride}"

    def save(self, *args, **kwargs):
        if not self.total_price:
            self.total_price = self.ride.price_per_seat * self.seats_booked
        super().save(*args, **kwargs)

