from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Review
from .serializers import ReviewSerializer, ReviewCreateSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet pour gérer les avis."""
    
    queryset = Review.objects.select_related('reviewer', 'reviewed_user', 'booking')

    def get_serializer_class(self):
        if self.action == 'create':
            return ReviewCreateSerializer
        return ReviewSerializer

    def get_queryset(self):
        queryset = super().get_queryset().filter(is_visible=True)
        
        # Filtrer par utilisateur évalué
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(reviewed_user_id=user_id)
        
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        return Response(
            ReviewSerializer(review).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def my_reviews(self, request):
        """Retourne les avis donnés par l'utilisateur."""
        reviews = self.queryset.filter(reviewer=request.user)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def received(self, request):
        """Retourne les avis reçus par l'utilisateur."""
        reviews = self.queryset.filter(reviewed_user=request.user)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

