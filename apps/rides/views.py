from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Ride
from .serializers import (
    RideListSerializer,
    RideDetailSerializer,
    RideCreateSerializer
)
from .filters import RideFilter


class RideViewSet(viewsets.ModelViewSet):
    """ViewSet pour gérer les trajets."""
    
    queryset = Ride.objects.select_related('driver').prefetch_related('stops')
    filter_backends = [DjangoFilterBackend]
    filterset_class = RideFilter

    def get_serializer_class(self):
        if self.action == 'list':
            return RideListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return RideCreateSerializer
        return RideDetailSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'search']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Par défaut, afficher uniquement les trajets à venir
        if self.action == 'list' and not self.request.query_params.get('all'):
            queryset = queryset.filter(
                departure_datetime__gte=timezone.now(),
                status='scheduled'
            )
        
        return queryset

    def perform_create(self, serializer):
        serializer.save(driver=self.request.user)

    def update(self, request, *args, **kwargs):
        ride = self.get_object()
        if ride.driver != request.user:
            return Response(
                {"error": "Vous ne pouvez modifier que vos propres trajets."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        ride = self.get_object()
        if ride.driver != request.user:
            return Response(
                {"error": "Vous ne pouvez supprimer que vos propres trajets."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Ne pas supprimer, marquer comme annulé
        ride.status = 'cancelled'
        ride.save()
        return Response({"message": "Trajet annulé avec succès."})

    @action(detail=False, methods=['get'])
    def my_rides(self, request):
        """Retourne les trajets de l'utilisateur connecté (en tant que conducteur)."""
        rides = self.queryset.filter(driver=request.user)
        serializer = RideListSerializer(rides, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Recherche de trajets avec filtres."""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = RideListSerializer(queryset, many=True)
        return Response(serializer.data)

