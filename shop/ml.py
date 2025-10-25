# shop/ml.py
from collections import Counter
from django.db.models import Count
from .models import Product, OrderItem


# -------------------------------
# 1. Collaborative Filtering (Co-Purchase Based)
# -------------------------------
def recommend_collaborative(product_id, top_n=5):
    """
    Recommend products based on what other users bought together
    with the given product.
    """
    # Get all order items where this product was bought
    order_items = OrderItem.objects.filter(product_id=product_id)
    order_ids = order_items.values_list("order_id", flat=True)

    # Find all other products in those orders (excluding the given one)
    co_purchased = (
        OrderItem.objects.filter(order_id__in=order_ids)
        .exclude(product_id=product_id)
        .values("product_id")
        .annotate(freq=Count("product_id"))
        .order_by("-freq")
    )

    # Get top N product objects
    product_ids = [item["product_id"] for item in co_purchased[:top_n]]
    return Product.objects.filter(id__in=product_ids)


# -------------------------------
# 2. Content-Based (Same Category)
# -------------------------------
def recommend_content(product, top_n=5):
    """
    Recommend products from the same category as the given product.
    """
    return (
        Product.objects.filter(category=product.category)
        .exclude(id=product.id)
        .order_by("-created")[:top_n]
    )


# -------------------------------
# 3. Hybrid Recommendation
# -------------------------------
def recommend_hybrid(product_id, top_n=5):
    """
    Combine collaborative and content-based recommendations.
    If collaborative results are sparse, fallback to content-based.
    """
    product = Product.objects.get(id=product_id)

    # Collaborative recs
    collab_recs = list(recommend_collaborative(product_id, top_n))

    # If not enough collaborative results, add content-based ones
    if len(collab_recs) < top_n:
        needed = top_n - len(collab_recs)
        content_recs = list(recommend_content(product, top_n=needed))

        # Merge both lists (avoid duplicates)
        recs = collab_recs + [p for p in content_recs if p not in collab_recs]
        return recs
    return collab_recs
