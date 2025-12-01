from rest_framework import serializers
from .models import Ride, RideStop
from apps.users.serializers import UserPublicSerializer


class RideStopSerializer(serializers.ModelSerializer):
    """Serializer pour les arrêts."""
    
    class Meta:
        model = RideStop
        fields = [
            'id', 'city', 'address', 'latitude', 'longitude',
            'estimated_time', 'order', 'price_from_start'
        ]


class RideListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des trajets."""
    
    driver = UserPublicSerializer(read_only=True)
    remaining_seats = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()

    class Meta:
        model = Ride
        fields = [
            'id', 'driver', 'departure_city', 'arrival_city',
            'departure_datetime', 'available_seats', 'remaining_seats',
            'price_per_seat', 'is_full', 'status'
        ]


class RideDetailSerializer(serializers.ModelSerializer):
    """Serializer détaillé pour un trajet."""
    
    driver = UserPublicSerializer(read_only=True)
    stops = RideStopSerializer(many=True, read_only=True)
    remaining_seats = serializers.ReadOnlyField()
    booked_seats = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()

    class Meta:
        model = Ride
        fields = [
            'id', 'driver', 'departure_city', 'departure_address',
            'departure_latitude', 'departure_longitude',
            'arrival_city', 'arrival_address',
            'arrival_latitude', 'arrival_longitude',
            'departure_datetime', 'estimated_arrival',
            'available_seats', 'booked_seats', 'remaining_seats',
            'price_per_seat', 'allows_luggage', 'allows_pets',
            'allows_smoking', 'is_women_only', 'description',
            'status', 'is_recurring', 'recurring_days',
            'stops', 'is_full', 'created_at'
        ]


class RideCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un trajet."""
    
    stops = RideStopSerializer(many=True, required=False)

    class Meta:
        model = Ride
        fields = [
            'departure_city', 'departure_address',
            'departure_latitude', 'departure_longitude',
            'arrival_city', 'arrival_address',
            'arrival_latitude', 'arrival_longitude',
            'departure_datetime', 'estimated_arrival',
            'available_seats', 'price_per_seat',
            'allows_luggage', 'allows_pets', 'allows_smoking',
            'is_women_only', 'description', 'is_recurring',
            'recurring_days', 'stops'
        ]

    def create(self, validated_data):
        stops_data = validated_data.pop('stops', [])
        ride = Ride.objects.create(**validated_data)
        
        for order, stop_data in enumerate(stops_data):
            RideStop.objects.create(ride=ride, order=order, **stop_data)
        
        return ride

    def update(self, instance, validated_data):
        stops_data = validated_data.pop('stops', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if stops_data is not None:
            instance.stops.all().delete()
            for order, stop_data in enumerate(stops_data):
                RideStop.objects.create(ride=instance, order=order, **stop_data)
        
        return instance

