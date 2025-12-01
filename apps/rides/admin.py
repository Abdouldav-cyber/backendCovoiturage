from django.contrib import admin
from .models import Ride, RideStop


class RideStopInline(admin.TabularInline):
    model = RideStop
    extra = 1


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'driver', 'departure_city', 'arrival_city',
        'departure_datetime', 'available_seats', 'price_per_seat', 'status'
    ]
    list_filter = ['status', 'departure_datetime', 'allows_luggage', 'allows_pets']
    search_fields = ['departure_city', 'arrival_city', 'driver__email']
    date_hierarchy = 'departure_datetime'
    inlines = [RideStopInline]

