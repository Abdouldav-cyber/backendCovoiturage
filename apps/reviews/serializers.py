from rest_framework import serializers
from .models import Review
from apps.users.serializers import UserPublicSerializer


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer pour les avis."""
    
    reviewer = UserPublicSerializer(read_only=True)
    reviewed_user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'booking', 'reviewer', 'reviewed_user',
            'overall_rating', 'punctuality_rating', 'comfort_rating',
            'communication_rating', 'comment', 'review_type',
            'created_at'
        ]
        read_only_fields = ['id', 'reviewer', 'reviewed_user', 'review_type', 'created_at']


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un avis."""
    
    booking_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Review
        fields = [
            'booking_id', 'overall_rating', 'punctuality_rating',
            'comfort_rating', 'communication_rating', 'comment'
        ]

    def validate(self, attrs):
        from apps.bookings.models import Booking
        
        booking_id = attrs.get('booking_id')
        user = self.context['request'].user
        
        try:
            booking = Booking.objects.select_related('ride', 'ride__driver', 'passenger').get(id=booking_id)
        except Booking.DoesNotExist:
            raise serializers.ValidationError({"booking_id": "Réservation non trouvée."})
        
        if booking.status != 'completed':
            raise serializers.ValidationError(
                {"error": "Vous ne pouvez évaluer qu'après la fin du trajet."}
            )
        
        # Déterminer le type d'avis et l'utilisateur évalué
        if booking.passenger == user:
            attrs['review_type'] = 'passenger_to_driver'
            attrs['reviewed_user'] = booking.ride.driver
        elif booking.ride.driver == user:
            attrs['review_type'] = 'driver_to_passenger'
            attrs['reviewed_user'] = booking.passenger
        else:
            raise serializers.ValidationError(
                {"error": "Vous n'êtes pas autorisé à évaluer cette réservation."}
            )
        
        # Vérifier si un avis existe déjà
        if Review.objects.filter(booking=booking, reviewer=user).exists():
            raise serializers.ValidationError(
                {"error": "Vous avez déjà évalué cette réservation."}
            )
        
        attrs['booking'] = booking
        attrs['reviewer'] = user
        return attrs

    def create(self, validated_data):
        validated_data.pop('booking_id')
        return Review.objects.create(**validated_data)

