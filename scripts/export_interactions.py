import os
import sys

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "OoO_store.settings")
django.setup()

from shop.models import Product, Category  

import  csv, random, datetime

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "OoO_store.settings")
django.setup()

from django.contrib.auth import get_user_model
from shop.models import Product

User = get_user_model()

def export_data():
    users = list(User.objects.all())
    products = list(Product.objects.all())
    interaction_types = ["view", "click", "purchase"]

    os.makedirs("data", exist_ok=True)

    # Export products
    with open("data/products.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["product_id", "name", "category", "price", "description"])
        for p in products:
            writer.writerow([p.id, p.name, p.category.name if p.category else "", p.price, p.description])

    # Export interactions (simulate if empty)
    with open("data/interactions.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "product_id", "interaction_type", "timestamp"])

        if users and products:
            for _ in range(200):  # simulate 200 interactions
                user = random.choice(users)
                product = random.choice(products)
                interaction = random.choice(interaction_types)
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([user.id, product.id, interaction, timestamp])

    print("✅ Data exported to /data")

if __name__ == "__main__":
    export_data()
