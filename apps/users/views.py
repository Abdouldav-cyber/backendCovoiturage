from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserPublicSerializer,
    DriverInfoSerializer
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Vue pour l'inscription des utilisateurs."""
    
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "message": "Inscription réussie !",
            "user": UserProfileSerializer(user).data
        }, status=status.HTTP_201_CREATED)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Vue pour consulter et modifier son propre profil."""
    
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user


class UserDetailView(generics.RetrieveAPIView):
    """Vue pour consulter le profil public d'un utilisateur."""
    
    queryset = User.objects.all()
    serializer_class = UserPublicSerializer
    lookup_field = 'id'


class DriverInfoView(generics.UpdateAPIView):
    """Vue pour mettre à jour les informations conducteur."""
    
    serializer_class = DriverInfoSerializer

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response({
            "message": "Informations conducteur mises à jour !",
            "data": response.data
        })


class ChangePasswordView(APIView):
    """Vue pour changer le mot de passe."""
    
    def post(self, request):
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not user.check_password(old_password):
            return Response(
                {"error": "L'ancien mot de passe est incorrect."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(new_password)
        user.save()
        return Response({"message": "Mot de passe modifié avec succès !"})

