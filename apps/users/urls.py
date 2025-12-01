from django.urls import path
from .views import (
    RegisterView,
    ProfileView,
    UserDetailView,
    DriverInfoView,
    ChangePasswordView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/driver/', DriverInfoView.as_view(), name='driver-info'),
    path('profile/change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('users/<int:id>/', UserDetailView.as_view(), name='user-detail'),
]

