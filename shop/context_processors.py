def cart_context(request):
    """
    Context processor to make cart data available to all templates
    """
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values()) if cart else 0
    
    return {
        'cart': cart,
        'cart_count': cart_count,
    }
