import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import joblib
import os

def train_content():
    products = pd.read_csv("data/products.csv")

    # Use product description + category as features
    products["text"] = products["name"].fillna("") + " " + products["category"].fillna("") + " " + products["description"].fillna("")

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(products["text"])

    # Save vectorizer + products
    os.makedirs("ml_models", exist_ok=True)
    joblib.dump(vectorizer, "ml_models/vectorizer.pkl")
    products.to_pickle("ml_models/products.pkl")

    print("✅ Content-based model trained (TF-IDF vectorizer + product data saved)")

if __name__ == "__main__":
    train_content()
