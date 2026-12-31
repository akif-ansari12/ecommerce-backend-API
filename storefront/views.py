from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from products.models import Product
from cart.models import Cart, CartItem
from accounts.models import User
from orders.models import Order, OrderItem
from django.db import transaction
from payments.models import Payment
from django.conf import settings
import razorpay

razorpay_client = razorpay.Client(
    auth=(
        settings.RAZORPAY_KEY_ID,
        settings.RAZORPAY_KEY_SECRET
    )
)


# Homepage
def home(request):
    products = Product.objects.all().order_by('-id')[:8]

    return render(request, 'storefront/home.html', {
        'products': products
    })


# Product Details
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(request, 'storefront/product_detail.html', {
        'product': product
    })


# Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            next_url = (
                request.GET.get('next')
                or request.POST.get('next')
            )

            if next_url and next_url.startswith('/') and not next_url.startswith('//'):
                return redirect(next_url)

            if user.role == 'seller':
                return redirect('seller_dashboard')

            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'storefront/login.html')


# Logout
def logout_view(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')


# Seller Dashboard
@login_required
def seller_dashboard(request):
    if request.user.role != 'seller':
        messages.error(request, 'Seller account required.')
        return redirect('home')

    products = Product.objects.filter(
        seller=request.user
    ).order_by('-id')

    return render(request, 'storefront/seller_dashboard.html', {
        'products': products
    })


# Add Product
@login_required
def add_product(request):
    if request.user.role != 'seller':
        messages.error(request, 'Only sellers can add products.')
        return redirect('home')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()

        if not name or not description or not price:
            messages.error(request, 'All fields are required.')

        else:
            try:
                price = float(price)

                if price <= 0:
                    raise ValueError

                Product.objects.create(
                    seller=request.user,
                    name=name,
                    description=description,
                    price=price
                )

                messages.success(
                    request,
                    'Product added successfully!'
                )

                return redirect('seller_dashboard')

            except ValueError:
                messages.error(
                    request,
                    'Enter a valid positive price.'
                )

    return render(request, 'storefront/add_product.html')


# Buyer Cart Page

@login_required
def buyer_cart(request):
    if request.user.role not in ['buyer', 'customer']:
        messages.error(request, 'Only buyers can access the cart.')
        return redirect('home')

    cart, _ = Cart.objects.get_or_create(user=request.user)

    # Handle cart actions
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        if action == 'increase':
            item.quantity += 1
            item.save()
            messages.success(request, 'Quantity increased.')

        elif action == 'decrease':
            if item.quantity > 1:
                item.quantity -= 1
                item.save()
                messages.success(request, 'Quantity decreased.')
            else:
                item.delete()
                messages.success(request, 'Product removed from cart.')

        elif action == 'remove':
            item.delete()
            messages.success(request, 'Product removed from cart.')

        return redirect('buyer_cart')

    items = cart.item.select_related('product').all()

    total = sum(
        item.product.price * item.quantity
        for item in items
    )

    return render(request, 'storefront/cart.html', {
        'items': items,
        'total': total
    })



# Add Product to Cart
@login_required
def add_product_to_cart(request, product_id):
    if request.method != 'POST':
        return redirect('home')

    if request.user.role not in ['buyer', 'customer']:
        messages.error(
            request,
            'Only buyers can add products to cart.'
        )
        return redirect('home')

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart, _ = Cart.objects.get_or_create(
        user=request.user
    )

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        item.quantity += 1

    item.save()

    messages.success(
        request,
        'Product added to your cart!'
    )

    return redirect('buyer_cart')



def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        role = request.POST.get('role', '')

        if not all([username, email, password, confirm_password, role]):
            messages.error(request, 'All fields are required.')

        elif role not in ['buyer', 'seller']:
            messages.error(request, 'Invalid account role.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')

        elif len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters.')

        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=role
            )

            login(request, user)
            messages.success(request, 'Account created successfully!')

            if role == 'seller':
                return redirect('seller_dashboard')

            return redirect('home')

    return render(request, 'storefront/register.html')



@login_required
def checkout(request):
    if request.user.role not in ['buyer', 'customer']:
        messages.error(request, 'Only buyers can checkout.')
        return redirect('home')

    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.item.select_related('product').all()

    if not items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('buyer_cart')

    total = sum(
        item.product.price * item.quantity
        for item in items
    )

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method not in ['cod', 'razorpay']:
            messages.error(request, 'Please select a valid payment method.')
            return redirect('checkout')

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                total_price=total,
                status='confirmed' if payment_method == 'cod' else 'pending'
            )

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

            payment = Payment.objects.create(
                order=order,
                amount=total,
                payment_method=payment_method,
                status='pending'
            )

        # Cash on Delivery
        if payment_method == 'cod':
            items.delete()

            messages.success(
                request,
                f'Order #{order.id} placed successfully!'
            )
            return redirect('order_success', order_id=order.id)

        # Razorpay Online Payment
        try:
            razorpay_order = razorpay_client.order.create({
                'amount': int(round(total * 100)),
                'currency': 'INR',
                'receipt': f'order_{order.id}'
            })

            payment.razorpay_order_id = razorpay_order['id']
            payment.save(update_fields=['razorpay_order_id'])

            return render(
                request,
                'storefront/razorpay_checkout.html',
                {
                    'order': order,
                    'payment': payment,
                    'razorpay_order_id': razorpay_order['id'],
                    'razorpay_key_id': settings.RAZORPAY_KEY_ID,
                    'amount_paise': int(round(total * 100)),
                }
            )

        except Exception:
            order.delete()
            messages.error(
                request,
                'Unable to initiate online payment. Please try again.'
            )
            return redirect('checkout')

    return render(request, 'storefront/checkout.html', {
        'items': items,
        'total': total
    })


@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'storefront/order_success.html', {
        'order': order
    })

@login_required
def my_orders(request):
    if request.user.role not in ['buyer', 'customer']:
        messages.error(request, 'Only buyers can view orders.')
        return redirect('home')

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related('items__product').order_by('-created_at')

    return render(request, 'storefront/my_orders.html', {
        'orders': orders
    })

@login_required
def order_detail_page(request, order_id):
    if request.user.role not in ['buyer', 'customer']:
        messages.error(request, 'Only buyers can view order details.')
        return redirect('home')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'storefront/order_detail.html', {
        'order': order
    })


@login_required
def verify_storefront_payment(request):
    if request.method != 'POST':
        return redirect('buyer_cart')

    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    if not all([
        razorpay_order_id,
        razorpay_payment_id,
        razorpay_signature
    ]):
        messages.error(request, 'Payment details are incomplete.')
        return redirect('my_orders')

    payment = get_object_or_404(
        Payment,
        razorpay_order_id=razorpay_order_id,
        order__user=request.user,
        payment_method='razorpay'
    )

    if payment.status == 'success':
        messages.info(request, 'This payment is already verified.')
        return redirect('order_success', order_id=payment.order.id)

    try:
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        })

        with transaction.atomic():
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.transaction_id = razorpay_payment_id
            payment.status = 'success'
            payment.save()

            order = payment.order
            order.status = 'confirmed'
            order.save(update_fields=['status'])

            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                cart.item.all().delete()

        messages.success(request, 'Payment successful! Your order is confirmed.')
        return redirect('order_success', order_id=order.id)

    except Exception:
        payment.status = 'failed'
        payment.save(update_fields=['status'])

        messages.error(request, 'Payment verification failed. Please contact support.')
        return redirect('my_orders')


@login_required
def cancel_order(request, order_id):
    if request.method != 'POST':
        return redirect('my_orders')

    if request.user.role not in ['buyer', 'customer']:
        messages.error(request, 'Only buyers can cancel orders.')
        return redirect('home')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    if order.status == 'cancelled':
        messages.warning(
            request,
            'This order is already cancelled.'
        )

    else:
        payment = Payment.objects.filter(
            order=order
        ).first()

        if payment and payment.status == 'success':
            messages.error(
                request,
                'Paid orders cannot be cancelled directly. Please contact support for a refund.'
            )

        else:
            order.status = 'cancelled'
            order.save(update_fields=['status'])

            if payment:
                payment.status = 'failed'
                payment.save(update_fields=['status'])

            messages.success(
                request,
                f'Order #{order.id} cancelled successfully.'
            )

    return redirect('order_detail_page', order_id=order.id)