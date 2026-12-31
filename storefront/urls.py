
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('checkout/', views.checkout, name='checkout'),

    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/add-product/', views.add_product, name='add_product'),

    path('cart/', views.buyer_cart, name='buyer_cart'),
    path('cart/add/<int:product_id>/', views.add_product_to_cart, name='add_product_to_cart'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order-detail/<int:order_id>/', views.order_detail_page, name='order_detail_page'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('payment/verify/', views.verify_storefront_payment, name='verify_storefront_payment'
),
]

