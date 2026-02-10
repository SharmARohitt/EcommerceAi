"""Context processors for global template variables."""
from .models import Cart


def cart_context(request):
    """Add cart information to all templates."""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        return {
            'cart_total_items': cart.total_items,
        }
    return {
        'cart_total_items': 0,
    }
