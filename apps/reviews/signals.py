from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Avg
from .models import Review


@receiver([post_save, post_delete], sender=Review)
def update_user_rating(sender, instance, **kwargs):
    """Met à jour la note moyenne de l'utilisateur évalué."""
    user = instance.reviewed_user
    avg_rating = Review.objects.filter(
        reviewed_user=user, is_visible=True
    ).aggregate(avg=Avg('overall_rating'))['avg']
    
    user.average_rating = avg_rating or 0
    user.save(update_fields=['average_rating'])

