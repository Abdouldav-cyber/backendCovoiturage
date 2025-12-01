from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_driver', 'is_verified']
    list_filter = ['is_driver', 'is_verified', 'is_staff', 'is_active']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone_number']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('phone_number', 'profile_picture', 'bio', 'date_of_birth')
        }),
        ('Informations conducteur', {
            'fields': ('is_driver', 'car_model', 'car_color', 'license_plate')
        }),
        ('Statistiques', {
            'fields': ('total_rides_as_driver', 'total_rides_as_passenger', 'average_rating')
        }),
        ('Vérification', {
            'fields': ('is_verified', 'verified_at')
        }),
    )

