from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Booking
from .serializers import (
    BookingSerializer,
    BookingCreateSerializer,
    BookingStatusSerializer
)


class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet pour gérer les réservations."""
    
    queryset = Booking.objects.select_related('ride', 'ride__driver', 'passenger')

    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        elif self.action == 'update_status':
            return BookingStatusSerializer
        return BookingSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # L'utilisateur peut voir ses réservations en tant que passager
        # ou les réservations sur ses trajets en tant que conducteur
        return queryset.filter(
            models.Q(passenger=user) | models.Q(ride__driver=user)
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def my_bookings(self, request):
        """Retourne les réservations de l'utilisateur en tant que passager."""
        bookings = self.queryset.filter(passenger=request.user)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def received(self, request):
        """Retourne les demandes de réservation reçues (pour conducteurs)."""
        bookings = self.queryset.filter(ride__driver=request.user)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Permet de confirmer, refuser ou annuler une réservation."""
        booking = self.get_object()
        serializer = BookingStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_status = serializer.validated_data['status']
        response_msg = serializer.validated_data.get('response', '')
        
        # Vérifications de permission
        if new_status in ['confirmed', 'rejected']:
            if booking.ride.driver != request.user:
                return Response(
                    {"error": "Seul le conducteur peut accepter ou refuser."},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        if new_status == 'cancelled':
            if booking.passenger != request.user and booking.ride.driver != request.user:
                return Response(
                    {"error": "Vous ne pouvez pas annuler cette réservation."},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # Mise à jour du statut
        booking.status = new_status
        
        if new_status == 'confirmed':
            booking.confirmed_at = timezone.now()
        elif new_status == 'cancelled':
            booking.cancelled_at = timezone.now()
            booking.cancellation_reason = response_msg
        
        if response_msg and new_status in ['confirmed', 'rejected']:
            booking.driver_response = response_msg
        
        booking.save()
        
        return Response({
            "message": f"Réservation {new_status}.",
            "booking": BookingSerializer(booking).data
        })


# Import models for Q lookup
from django.db import models

