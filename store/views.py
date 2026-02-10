"""
Production-ready views with optimizations.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.views.generic import ListView, DetailView
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db.models import Q, Prefetch
from django.core.paginator import Paginator
from django.conf import settings
from .models import (
    Product, Category, Cart, CartItem, Order, OrderItem, 
    UserInteraction, Review
)
from .recommendation.engine import get_engine
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def register_view(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create cart for new user
            Cart.objects.create(user=user)
            login(request, user)
            return redirect('store:home')
    else:
        form = UserCreationForm()
    
    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('store:home')
    else:
        form = AuthenticationForm()
    
    return render(request, 'store/login.html', {'form': form})


def logout_view(request):
    """User logout."""
    logout(request)
    return redirect('store:home')


# ============================================================================
# PRODUCT VIEWS
# ============================================================================

class ProductListView(ListView):
    """
    Optimized product listing with pagination and filtering.
    """
    model = Product
    template_name = 'store/product_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related('category')
        
        # Category filter
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Search
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Sorting
        sort_by = self.request.GET.get('sort', '-created_at')
        if sort_by in ['-created_at', 'price', '-price', '-average_rating']:
            queryset = queryset.order_by(sort_by)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class ProductDetailView(DetailView):
    """
    Optimized product detail view with recommendations.
    """
    model = Product
    template_name = 'store/product_detail.html'
    context_object_name = 'product'
    slug_field = 'slug'
    
    def get_queryset(self):
        return Product.objects.filter(is_active=True).select_related('category').prefetch_related(
            'attributes'
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object
        
        # Get reviews separately (not in prefetch to avoid slice issue)
        context['reviews'] = Review.objects.filter(
            product=product
        ).select_related('user').order_by('-created_at')[:10]
        
        # Track view interaction
        if self.request.user.is_authenticated:
            UserInteraction.objects.create(
                user=self.request.user,
                product=product,
                interaction_type='view'
            )
        
        # Get recommendations
        if self.request.user.is_authenticated:
            engine = get_engine()
            recommended_ids = engine.get_hybrid_recommendations(
                self.request.user.id,
                n_recommendations=6
            )
            context['recommended_products'] = Product.objects.filter(
                id__in=recommended_ids,
                is_active=True
            ).select_related('category')[:6]
        else:
            # Show popular products for anonymous users
            context['recommended_products'] = Product.objects.filter(
                is_active=True
            ).order_by('-average_rating', '-total_reviews')[:6]
        
        return context


def home_view(request):
    """Home page with personalized recommendations."""
    context = {}
    
    # Featured products
    context['featured_products'] = Product.objects.filter(
        is_active=True
    ).select_related('category').order_by('-average_rating')[:8]
    
    # Personalized recommendations for authenticated users
    if request.user.is_authenticated:
        engine = get_engine()
        recommended_ids = engine.get_hybrid_recommendations(
            request.user.id,
            n_recommendations=8
        )
        context['recommended_products'] = Product.objects.filter(
            id__in=recommended_ids,
            is_active=True
        ).select_related('category')
    
    context['categories'] = Category.objects.all()[:6]
    
    return render(request, 'store/home.html', context)


# ============================================================================
# CART VIEWS
# ============================================================================

@login_required
def cart_view(request):
    """Shopping cart view."""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'store/cart.html', context)


@login_required
@require_POST
def add_to_cart(request, product_id):
    """Add product to cart (AJAX)."""
    try:
        product = get_object_or_404(Product, id=product_id, is_active=True)
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 1}
        )
        
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        # Track interaction
        UserInteraction.objects.create(
            user=request.user,
            product=product,
            interaction_type='cart'
        )
        
        return JsonResponse({
            'success': True,
            'cart_total': cart.total_items,
            'message': f'{product.name} added to cart'
        })
    except Exception as e:
        logger.error(f"Error adding to cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Remove item from cart (AJAX)."""
    try:
        cart = get_object_or_404(Cart, user=request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()
        
        return JsonResponse({
            'success': True,
            'cart_total': cart.total_items,
            'message': 'Item removed from cart'
        })
    except Exception as e:
        logger.error(f"Error removing from cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def update_cart_quantity(request, item_id):
    """Update cart item quantity (AJAX)."""
    try:
        cart = get_object_or_404(Cart, user=request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            return JsonResponse({'success': False, 'error': 'Invalid quantity'}, status=400)
        
        cart_item.quantity = quantity
        cart_item.save()
        
        return JsonResponse({
            'success': True,
            'subtotal': float(cart_item.subtotal),
            'cart_total': float(cart.total_price)
        })
    except Exception as e:
        logger.error(f"Error updating cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


# ============================================================================
# ORDER VIEWS
# ============================================================================

@login_required
def checkout_view(request):
    """Checkout simulation."""
    cart = get_object_or_404(Cart, user=request.user)
    
    if not cart.items.exists():
        return redirect('store:cart')
    
    if request.method == 'POST':
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=cart.total_price,
            status='pending'
        )
        
        # Create order items and track purchases
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            
            # Track purchase interaction
            UserInteraction.objects.create(
                user=request.user,
                product=cart_item.product,
                interaction_type='purchase'
            )
        
        # Clear cart
        cart.items.all().delete()
        
        return redirect('store:order_detail', order_id=order.id)
    
    context = {
        'cart': cart,
        'cart_items': cart.items.select_related('product').all()
    }
    return render(request, 'store/checkout.html', context)


@login_required
def order_list_view(request):
    """User's order history."""
    orders = Order.objects.filter(user=request.user).prefetch_related(
        Prefetch('items', queryset=OrderItem.objects.select_related('product'))
    ).order_by('-created_at')
    
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'store/order_list.html', {'page_obj': page_obj})


@login_required
def order_detail_view(request, order_id):
    """Order detail view."""
    order = get_object_or_404(
        Order.objects.prefetch_related(
            Prefetch('items', queryset=OrderItem.objects.select_related('product'))
        ),
        id=order_id,
        user=request.user
    )
    return render(request, 'store/order_detail.html', {'order': order})


# ============================================================================
# RECOMMENDATION INTERACTION VIEWS
# ============================================================================

@login_required
@require_POST
def like_product(request, product_id):
    """Like a product (AJAX)."""
    try:
        product = get_object_or_404(Product, id=product_id, is_active=True)
        engine = get_engine()
        
        # Update interaction
        engine.update_user_interaction(
            request.user.id,
            str(product_id),
            'like'
        )
        
        # Get updated recommendations
        recommended_ids = engine.get_hybrid_recommendations(
            request.user.id,
            n_recommendations=6
        )
        
        return JsonResponse({
            'success': True,
            'message': f'You liked {product.name}',
            'recommended_ids': recommended_ids
        })
    except Exception as e:
        logger.error(f"Error liking product: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def dislike_product(request, product_id):
    """Dislike a product (AJAX)."""
    try:
        product = get_object_or_404(Product, id=product_id, is_active=True)
        engine = get_engine()
        
        # Update interaction
        engine.update_user_interaction(
            request.user.id,
            str(product_id),
            'dislike'
        )
        
        # Get updated recommendations
        recommended_ids = engine.get_hybrid_recommendations(
            request.user.id,
            n_recommendations=6
        )
        
        return JsonResponse({
            'success': True,
            'message': f'You disliked {product.name}',
            'recommended_ids': recommended_ids
        })
    except Exception as e:
        logger.error(f"Error disliking product: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
def get_recommendations_api(request):
    """Get recommendations API endpoint."""
    try:
        n = int(request.GET.get('n', settings.RECOMMENDATION_COUNT))
        engine = get_engine()
        
        recommended_ids = engine.get_hybrid_recommendations(
            request.user.id,
            n_recommendations=n
        )
        
        products = Product.objects.filter(
            id__in=recommended_ids,
            is_active=True
        ).select_related('category')
        
        # Maintain order from recommendations
        product_dict = {str(p.id): p for p in products}
        ordered_products = [product_dict[pid] for pid in recommended_ids if pid in product_dict]
        
        data = [{
            'id': str(p.id),
            'name': p.name,
            'slug': p.slug,
            'price': float(p.price),
            'image': p.image.url if p.image else None,
            'rating': float(p.average_rating),
        } for p in ordered_products]
        
        return JsonResponse({'success': True, 'products': data})
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
