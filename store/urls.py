"""URL configuration for store app."""
from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    # Home
    path('', views.home_view, name='home'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Products
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('product/<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<uuid:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    
    # Orders
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.order_list_view, name='order_list'),
    path('order/<uuid:order_id>/', views.order_detail_view, name='order_detail'),
    
    # Recommendations
    path('api/recommendations/', views.get_recommendations_api, name='recommendations_api'),
    path('api/like/<uuid:product_id>/', views.like_product, name='like_product'),
    path('api/dislike/<uuid:product_id>/', views.dislike_product, name='dislike_product'),
]
