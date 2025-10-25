import csv
from django.core.management.base import BaseCommand
from shop.models import Product, Category
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = "Export product and user interaction data to CSV"

    def handle(self, *args, **kwargs):
        # Export products
        with open("products.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["product_id", "name", "category", "brand", "price", "description"])
            for p in Product.objects.all():
                writer.writerow([p.id, p.name, p.category.name, getattr(p, "brand", ""), p.price, p.description])

        # Export dummy interactions (if you have a cart/order model)
        with open("interactions.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["user_id", "product_id", "interaction_type", "timestamp"])
            # Example: if you have Order/Cart models, loop here
            # For now, just leave empty
