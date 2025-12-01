from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.bookings.models import Booking


class Review(models.Model):
    """Modèle représentant un avis sur un trajet."""
    
    booking = models.OneToOneField(
        Booking, on_delete=models.CASCADE,
        related_name='review',
        verbose_name="Réservation"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        verbose_name="Évaluateur"
    )
    reviewed_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_received',
        verbose_name="Utilisateur évalué"
    )
    
    # Notes (1-5 étoiles)
    overall_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Note globale"
    )
    punctuality_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True,
        verbose_name="Ponctualité"
    )
    comfort_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True,
        verbose_name="Confort"
    )
    communication_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True,
        verbose_name="Communication"
    )
    
    # Commentaire
    comment = models.TextField(
        max_length=1000, blank=True,
        verbose_name="Commentaire"
    )
    
    # Type d'avis
    REVIEW_TYPE_CHOICES = [
        ('passenger_to_driver', 'Passager vers Conducteur'),
        ('driver_to_passenger', 'Conducteur vers Passager'),
    ]
    review_type = models.CharField(
        max_length=25, choices=REVIEW_TYPE_CHOICES,
        verbose_name="Type d'avis"
    )
    
    # Modération
    is_visible = models.BooleanField(default=True)
    is_flagged = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Avis"
        verbose_name_plural = "Avis"
        ordering = ['-created_at']

    def __str__(self):
        return f"Avis de {self.reviewer} sur {self.reviewed_user} ({self.overall_rating}★)"

