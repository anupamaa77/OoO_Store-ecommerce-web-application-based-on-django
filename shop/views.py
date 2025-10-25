from django.shortcuts import render, get_object_or_404, redirect
from django.shortcuts import render
from django.contrib import messages
from .models import Category, Product, Order, OrderItem
from .forms import ContactForm, OrderCreateForm
from .recommender import get_similar_products
from shop.ml import recommend_content, recommend_hybrid


def home(request):
    categories = Category.objects.all()
    featured_products = Product.objects.filter(available=True)[:8]  # Get 8 available products
    return render(request, "shop/home.html", {
        'categories': categories,
        'featured_products': featured_products
    })

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    query = request.GET.get("q")
    if query:
        products = products.filter(name__icontains=query)
    return render(request, "shop/product/list.html", {"category": category, "categories": categories, "products": products})

def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug)

    # Get recommendations
    recommendations = recommend_hybrid(product.id, top_n=5)

    return render(request, "shop/product/detail.html", {
        "product": product,
        "recommendations": recommendations,
    })
    product = get_object_or_404(Product, id=id, slug=slug)

    # --- Content-based recommendations ---
    content_recs = recommend_content(product.id, top_n=4)

    # Fetch full product objects for template
    content_products = Product.objects.filter(id__in=[rec["product_id"] for rec in content_recs])

    # --- Collaborative filtering recommendations (if user is logged in) ---
    collab_products = []
    if request.user.is_authenticated:
        collab_recs = recommend_collab(request.user.id, top_n=4)
        collab_products = Product.objects.filter(id__in=[rec["product_id"] for rec in collab_recs])

    context = {
        "product": product,
        "recommendations": content_products,  # for your existing "You may also like" section
        "collab_recommendations": collab_products,  # optional separate section
    }
    return render(request, "product/detail.html", context)
    product = get_object_or_404(Product, id=id, slug=slug, available=True)
    all_products = Product.objects.filter(available=True)
    recommendations = get_similar_products(product, all_products, top_n=4)

    return render(request, "shop/product/detail.html", {
        "product": product,
        "recommendations": recommendations
    })

def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    
    cart = request.session.get("cart", {})
    
    product_id_str = str(product_id)
    
    cart[product_id_str] = cart.get(product_id_str, 0) + 1
    
    request.session["cart"] = cart
    request.session.modified = True 
   
    return redirect("shop:cart_detail")

def cart_remove(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    
    cart = request.session.get("cart", {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        del cart[product_id_str]
        request.session["cart"] = cart
        request.session.modified = True
    
    return redirect("shop:cart_detail")

def cart_remove_one(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    
    cart = request.session.get("cart", {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        if cart[product_id_str] > 1:
            cart[product_id_str] -= 1
        else:
            del cart[product_id_str]
        
        request.session["cart"] = cart
        request.session.modified = True
    
    return redirect("shop:cart_detail")

def cart_detail(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total_price = 0
    
    for product_id_str, quantity in cart.items():
        try:
            product = Product.objects.get(id=int(product_id_str), available=True)
            item_total = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
            total_price += item_total
        except (Product.DoesNotExist, ValueError):
            continue
    
    return render(request, "shop/cart/detail.html", {
        "cart_items": cart_items,
        "total_price": total_price,
        "cart": cart  
    })
def checkout(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total_price = 0

    for product_id_str, quantity in cart.items():
        try:
            product = Product.objects.get(id=int(product_id_str), available=True)
            item_total = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
            total_price += item_total
        except (Product.DoesNotExist, ValueError):
            continue

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()

            # create order items
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['product'].price,
                    quantity=item['quantity']
                )

            # clear cart
            request.session["cart"] = {}
            request.session.modified = True

            return render(request, "shop/order_created.html", {"order": order})
    else:
        form = OrderCreateForm()

    return render(request, "shop/cart/checkout.html", {
        "cart_items": cart_items,
        "total_price": total_price,
        "form": form,
    })


def about(request):
    return render(request, "shop/about.html")

def contact(request):
    return render(request, "shop/contact.html")

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully! ✅")
            return redirect("shop:contact")  # redirect to same page
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})