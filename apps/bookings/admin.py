from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'ride', 'passenger', 'seats_booked',
        'total_price', 'status', 'payment_status', 'created_at'
    ]
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['passenger__email', 'ride__departure_city', 'ride__arrival_city']
    date_hierarchy = 'created_at'

