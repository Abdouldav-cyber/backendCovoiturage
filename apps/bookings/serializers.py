from rest_framework import serializers
from .models import Booking
from apps.rides.serializers import RideListSerializer
from apps.users.serializers import UserPublicSerializer


class BookingSerializer(serializers.ModelSerializer):
    """Serializer pour les réservations."""
    
    ride = RideListSerializer(read_only=True)
    passenger = UserPublicSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'ride', 'passenger', 'seats_booked', 'total_price',
            'pickup_location', 'dropoff_location', 'status', 'payment_status',
            'message', 'driver_response', 'confirmed_at', 'cancelled_at',
            'created_at'
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une réservation."""
    
    ride_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Booking
        fields = [
            'ride_id', 'seats_booked', 'pickup_location',
            'dropoff_location', 'message'
        ]

    def validate(self, attrs):
        from apps.rides.models import Ride
        
        ride_id = attrs.get('ride_id')
        seats = attrs.get('seats_booked', 1)
        user = self.context['request'].user
        
        try:
            ride = Ride.objects.get(id=ride_id)
        except Ride.DoesNotExist:
            raise serializers.ValidationError({"ride_id": "Trajet non trouvé."})
        
        if ride.driver == user:
            raise serializers.ValidationError(
                {"error": "Vous ne pouvez pas réserver votre propre trajet."}
            )
        
        if Booking.objects.filter(ride=ride, passenger=user).exclude(
            status__in=['cancelled', 'rejected']
        ).exists():
            raise serializers.ValidationError(
                {"error": "Vous avez déjà une réservation pour ce trajet."}
            )
        
        if seats > ride.remaining_seats:
            raise serializers.ValidationError(
                {"seats_booked": f"Seulement {ride.remaining_seats} places disponibles."}
            )
        
        attrs['ride'] = ride
        return attrs

    def create(self, validated_data):
        validated_data.pop('ride_id')
        ride = validated_data.pop('ride')
        booking = Booking.objects.create(
            ride=ride,
            passenger=self.context['request'].user,
            total_price=ride.price_per_seat * validated_data.get('seats_booked', 1),
            **validated_data
        )
        return booking


class BookingStatusSerializer(serializers.Serializer):
    """Serializer pour changer le statut d'une réservation."""
    
    status = serializers.ChoiceField(choices=['confirmed', 'rejected', 'cancelled'])
    response = serializers.CharField(required=False, allow_blank=True)

