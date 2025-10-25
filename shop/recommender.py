from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np

def get_similar_products(product, all_products, top_n=4):
    """
    Recommend similar products based on category + description text.
    """
    if not all_products:
        return []

    # Create text features (category + description)
    docs = []
    ids = []
    for p in all_products:
        text = f"{p.category.name} {p.description}"
        docs.append(text)
        ids.append(p.id)

    # Vectorize descriptions
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(docs)

    # Find index of current product
    try:
        idx = ids.index(product.id)
    except ValueError:
        return []

    # Compute cosine similarity
    cosine_sim = linear_kernel(tfidf_matrix[idx:idx+1], tfidf_matrix).flatten()

    # Get top similar products (excluding self)
    similar_indices = cosine_sim.argsort()[::-1][1:top_n+1]
    similar_ids = [ids[i] for i in similar_indices]

    # Return product objects
    return [p for p in all_products if p.id in similar_ids]
