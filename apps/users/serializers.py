from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer pour l'inscription des utilisateurs."""
    
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone_number'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                "password": "Les mots de passe ne correspondent pas."
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer pour le profil utilisateur."""
    
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name', 'full_name',
            'phone_number', 'profile_picture', 'bio', 'date_of_birth',
            'is_driver', 'car_model', 'car_color', 'license_plate',
            'total_rides_as_driver', 'total_rides_as_passenger', 'average_rating',
            'is_verified', 'created_at'
        ]
        read_only_fields = [
            'id', 'email', 'total_rides_as_driver', 'total_rides_as_passenger',
            'average_rating', 'is_verified', 'created_at'
        ]


class UserPublicSerializer(serializers.ModelSerializer):
    """Serializer pour les informations publiques d'un utilisateur."""
    
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'first_name', 'full_name', 'profile_picture',
            'is_driver', 'car_model', 'average_rating', 'is_verified',
            'total_rides_as_driver', 'total_rides_as_passenger'
        ]


class DriverInfoSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour les informations conducteur."""
    
    class Meta:
        model = User
        fields = ['is_driver', 'car_model', 'car_color', 'license_plate']

