from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'reviewer', 'reviewed_user', 'overall_rating',
        'review_type', 'is_visible', 'created_at'
    ]
    list_filter = ['overall_rating', 'review_type', 'is_visible', 'is_flagged']
    search_fields = ['reviewer__email', 'reviewed_user__email', 'comment']
    date_hierarchy = 'created_at'

