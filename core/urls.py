"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    # Admin Panel
    path('admin/', admin.site.urls),

    # Frontend - Storefront
    path('', include('storefront.urls')),

    # Authentication APIs
    path('api/auth/', include('accounts.urls')),

    # Product APIs
    path('api/products/', include('products.urls')),

    # Order APIs
    path('api/orders/', include('orders.urls')),

    # Payment APIs
    path('api/payments/', include('payments.urls')),

    # Review APIs
    path('api/reviews/', include('reviews.urls')),

    # Cart APIs
    path('api/cart/', include('cart.urls')),

]
