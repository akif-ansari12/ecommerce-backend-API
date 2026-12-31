
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Cart, CartItem
from products.models import Product
from .serializers import CartItemSerializer


# Add product to cart
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request):

    product_id = request.data.get('product_id')

    try:
        quantity = int(request.data.get('quantity', 1))
    except (TypeError, ValueError):
        return Response(
            {"error": "Invalid quantity"},
            status=400
        )

    if not product_id:
        return Response(
            {"error": "product_id required"},
            status=400
        )

    if quantity <= 0:
        return Response(
            {"error": "Quantity must be greater than zero"},
            status=400
        )

    product = get_object_or_404(Product, id=product_id)

    cart, _ = Cart.objects.get_or_create(user=request.user)

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if created:
        item.quantity = quantity
    else:
        item.quantity += quantity

    item.save()

    return Response({
        "msg": "Product added to cart",
        "item_id": item.id,
        "quantity": item.quantity
    })


# View cart
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def view_cart(request):

    cart, _ = Cart.objects.get_or_create(user=request.user)

    # Correct related name: item
    items = cart.item.select_related('product').all()

    data = CartItemSerializer(items, many=True).data

    total = sum(
        item.product.price * item.quantity
        for item in items
    )

    return Response({
        "items": data,
        "total": total
    })


# Update quantity or remove item
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_item(request):

    item_id = request.data.get('item_id')

    try:
        quantity = int(request.data.get('quantity', 0))
    except (TypeError, ValueError):
        return Response(
            {"error": "Invalid quantity"},
            status=400
        )

    if not item_id:
        return Response(
            {"error": "item_id required"},
            status=400
        )

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    if quantity <= 0:
        item.delete()
        return Response({"msg": "Item removed from cart"})

    item.quantity = quantity
    item.save()

    return Response({
        "msg": "Cart updated",
        "quantity": item.quantity
    })
