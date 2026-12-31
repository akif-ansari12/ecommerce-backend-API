from rest_framework import viewsets, permissions
from .models import Product
from .serializers import ProductSerializer


# Seller permission
class IsSeller(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'seller'
        )


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated and user.role == 'seller':
            return Product.objects.filter(seller=user)

        return Product.objects.all()

    def get_permissions(self):
        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsSeller()]

        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)