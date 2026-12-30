from .site_config import CAFE_INFO


def cafe_context(request):
    cart = request.session.get('cart', {})
    cart_count = sum(int(qty) for qty in cart.values()) if isinstance(cart, dict) else 0
    return {
        'cafe_info': CAFE_INFO,
        'cart_count': cart_count,
    }
