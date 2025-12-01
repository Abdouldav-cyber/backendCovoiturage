import django_filters
from .models import Ride


class RideFilter(django_filters.FilterSet):
    """Filtres pour la recherche de trajets."""
    
    departure_city = django_filters.CharFilter(lookup_expr='icontains')
    arrival_city = django_filters.CharFilter(lookup_expr='icontains')
    
    date_from = django_filters.DateTimeFilter(
        field_name='departure_datetime', lookup_expr='gte'
    )
    date_to = django_filters.DateTimeFilter(
        field_name='departure_datetime', lookup_expr='lte'
    )
    
    min_price = django_filters.NumberFilter(
        field_name='price_per_seat', lookup_expr='gte'
    )
    max_price = django_filters.NumberFilter(
        field_name='price_per_seat', lookup_expr='lte'
    )
    
    min_seats = django_filters.NumberFilter(
        field_name='available_seats', lookup_expr='gte'
    )
    
    allows_luggage = django_filters.BooleanFilter()
    allows_pets = django_filters.BooleanFilter()
    is_women_only = django_filters.BooleanFilter()

    class Meta:
        model = Ride
        fields = [
            'departure_city', 'arrival_city', 'status',
            'allows_luggage', 'allows_pets', 'is_women_only'
        ]

