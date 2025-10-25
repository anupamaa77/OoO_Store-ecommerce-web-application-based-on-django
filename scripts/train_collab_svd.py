import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib

# Load interactions
df = pd.read_csv("data/interactions.csv")

# Create user-item matrix (users as rows, products as columns)
user_item_matrix = df.pivot_table(
    index="user_id",
    columns="product_id",
    values="interaction_type",  # or 1 for purchase, 0 otherwise
    aggfunc="count",
    fill_value=0
)

# Compute similarity between users
user_similarity = cosine_similarity(user_item_matrix)

# Save both matrix & similarity
joblib.dump({
    "user_item_matrix": user_item_matrix,
    "user_similarity": user_similarity
}, "ml_models/collab_cosine.pkl")

print("✅ Collaborative filtering (cosine similarity) model trained and saved.")
