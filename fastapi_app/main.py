"""
OoO Store FastAPI Application
High-performance API with Django ORM integration using sync_to_async
"""

from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import os
import sys
import django
import traceback
from asgiref.sync import sync_to_async

# Add Django project to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'OoO_store.settings')

try:
    django.setup()
    from shop.models import Category, Product
except Exception as e:
    print(f"Failed to setup Django: {e}")
    traceback.print_exc()

# Pydantic Models
class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str
    thumbnail: Optional[str] = None
    products_count: int = 0

class ProductResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    price: float
    stock: int
    available: bool
    image: Optional[str] = None
    category_id: int
    category_name: str
    created: datetime
    updated: datetime

# FastAPI app
app = FastAPI(
    title="OoO Store API",
    description="High-performance API for OoO Store e-commerce platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "OoO Store API", "status": "running"}

@app.get("/health")
async def health_check():
    try:
        category_count = await sync_to_async(Category.objects.count)()
        product_count = await sync_to_async(Product.objects.count)()
        return {
            "status": "healthy", 
            "timestamp": datetime.utcnow(),
            "categories": category_count,
            "products": product_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow()
        }

@app.get("/categories", response_model=List[CategoryResponse])
async def get_categories():
    """Get all categories"""
    try:
        categories = await sync_to_async(list)(Category.objects.all())
        result = []
        for category in categories:
            # Safely get products count
            try:
                products_count = await sync_to_async(category.products.count)()
            except:
                products_count = 0
            
            # Safely get thumbnail
            thumbnail = None
            if category.thumbnail:
                thumbnail = str(category.thumbnail)
            
            result.append(CategoryResponse(
                id=category.id,
                name=category.name,
                slug=category.slug,
                thumbnail=thumbnail,
                products_count=products_count
            ))
        return result
    except Exception as e:
        print(f"Error in get_categories: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/products", response_model=List[ProductResponse])
async def get_products(
    skip: int = Query(0, description="Number of products to skip"),
    limit: int = Query(50, description="Number of products to return"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    available_only: bool = Query(True, description="Show only available products"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    search: Optional[str] = Query(None, description="Search in product name and description"),
    sort_by: str = Query("name", description="Sort by: name, price, created, updated"),
    sort_order: str = Query("asc", description="Sort order: asc or desc")
):
    """Get products with advanced filtering, pagination, and sorting"""
    try:
        # Build query
        query = Product.objects.select_related('category')
        
        # Apply filters
        if available_only:
            query = query.filter(available=True)
        
        if category_id:
            query = query.filter(category_id=category_id)
        
        if min_price is not None:
            query = query.filter(price__gte=min_price)
        
        if max_price is not None:
            query = query.filter(price__lte=max_price)
        
        if search:
            query = query.filter(
                name__icontains=search
            ) | query.filter(
                description__icontains=search
            )
        
        # Apply sorting
        sort_field = sort_by
        if sort_order.lower() == "desc":
            sort_field = f"-{sort_by}"
        
        query = query.order_by(sort_field)
        
        # Apply pagination
        products = await sync_to_async(list)(query[skip:skip+limit])
        
        result = []
        for product in products:
            # Safely get image
            image = None
            if product.image:
                image = str(product.image)
            
            result.append(ProductResponse(
                id=product.id,
                name=product.name,
                slug=product.slug,
                description=product.description or "",
                price=float(product.price),
                stock=product.stock,
                available=product.available,
                image=image,
                category_id=product.category.id,
                category_name=product.category.name,
                created=product.created,
                updated=product.updated
            ))
        return result
    except Exception as e:
        print(f"Error in get_products: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/products/search", response_model=List[ProductResponse])
async def search_products(
    q: str = Query(..., description="Search query"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    available_only: bool = Query(True, description="Show only available products"),
    limit: int = Query(20, description="Number of results to return")
):
    """Search products with advanced filtering"""
    try:
        query = Product.objects.select_related('category')
        
        if available_only:
            query = query.filter(available=True)
        
        if category_id:
            query = query.filter(category_id=category_id)
        
        if min_price is not None:
            query = query.filter(price__gte=min_price)
        
        if max_price is not None:
            query = query.filter(price__lte=max_price)
        
        # Search in name and description
        query = query.filter(
            name__icontains=q
        ) | query.filter(
            description__icontains=q
        )
        
        products = await sync_to_async(list)(query[:limit])
        
        result = []
        for product in products:
            image = None
            if product.image:
                image = str(product.image)
            
            result.append(ProductResponse(
                id=product.id,
                name=product.name,
                slug=product.slug,
                description=product.description or "",
                price=float(product.price),
                stock=product.stock,
                available=product.available,
                image=image,
                category_id=product.category.id,
                category_name=product.category.name,
                created=product.created,
                updated=product.updated
            ))
        return result
    except Exception as e:
        print(f"Error in search_products: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/products/featured", response_model=List[ProductResponse])
async def get_featured_products(
    limit: int = Query(8, description="Number of featured products to return")
):
    """Get featured products (newest available products)"""
    try:
        products = await sync_to_async(list)(
            Product.objects.select_related('category')
            .filter(available=True)
            .order_by('-created')[:limit]
        )
        
        result = []
        for product in products:
            image = None
            if product.image:
                image = str(product.image)
            
            result.append(ProductResponse(
                id=product.id,
                name=product.name,
                slug=product.slug,
                description=product.description or "",
                price=float(product.price),
                stock=product.stock,
                available=product.available,
                image=image,
                category_id=product.category.id,
                category_name=product.category.name,
                created=product.created,
                updated=product.updated
            ))
        return result
    except Exception as e:
        print(f"Error in get_featured_products: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/products/category/{category_id}", response_model=List[ProductResponse])
async def get_products_by_category(
    category_id: int = Path(..., description="Category ID"),
    skip: int = Query(0, description="Number of products to skip"),
    limit: int = Query(50, description="Number of products to return"),
    available_only: bool = Query(True, description="Show only available products")
):
    """Get products by category with pagination"""
    try:
        query = Product.objects.select_related('category').filter(category_id=category_id)
        
        if available_only:
            query = query.filter(available=True)
        
        products = await sync_to_async(list)(query[skip:skip+limit])
        
        result = []
        for product in products:
            image = None
            if product.image:
                image = str(product.image)
            
            result.append(ProductResponse(
                id=product.id,
                name=product.name,
                slug=product.slug,
                description=product.description or "",
                price=float(product.price),
                stock=product.stock,
                available=product.available,
                image=image,
                category_id=product.category.id,
                category_name=product.category.name,
                created=product.created,
                updated=product.updated
            ))
        return result
    except Exception as e:
        print(f"Error in get_products_by_category: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int = Path(..., description="Product ID")):
    """Get specific product by ID"""
    try:
        product = await sync_to_async(Product.objects.select_related('category').get)(id=product_id)
        
        # Safely get image
        image = None
        if product.image:
            image = str(product.image)
        
        return ProductResponse(
            id=product.id,
            name=product.name,
            slug=product.slug,
            description=product.description or "",
            price=float(product.price),
            stock=product.stock,
            available=product.available,
            image=image,
            category_id=product.category.id,
            category_name=product.category.name,
            created=product.created,
            updated=product.updated
        )
    except Product.DoesNotExist:
        raise HTTPException(status_code=404, detail="Product not found")
    except Exception as e:
        print(f"Error in get_product: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/analytics/stats")
async def get_analytics():
    """Get store analytics and statistics"""
    try:
        total_products = await sync_to_async(Product.objects.count)()
        available_products = await sync_to_async(Product.objects.filter(available=True).count)()
        total_categories = await sync_to_async(Category.objects.count)()
        
        # Get price statistics
        products = await sync_to_async(list)(Product.objects.filter(available=True))
        if products:
            prices = [float(p.price) for p in products]
            min_price = min(prices)
            max_price = max(prices)
            avg_price = sum(prices) / len(prices)
        else:
            min_price = max_price = avg_price = 0
        
        return {
            "total_products": total_products,
            "available_products": available_products,
            "total_categories": total_categories,
            "price_range": {
                "min": min_price,
                "max": max_price,
                "average": round(avg_price, 2)
            }
        }
    except Exception as e:
        print(f"Error in get_analytics: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)