# OoO Store Hybrid API - Quick Setup

## 🚀 What You Have Now

Your OoO Store now has a **hybrid architecture**:

- **Django (Port 8000)**: Your existing web application with admin panel, cart, orders
- **FastAPI (Port 8001)**: High-performance API for mobile apps and external integrations

## 📦 Installation

The FastAPI dependencies are already installed in your virtual environment.

## 🏃‍♂️ Quick Start

### Option 1: Start Both Servers (Recommended)
```bash
# Activate virtual environment
oenv\Scripts\activate.bat

# Start both Django and FastAPI
python start_hybrid.py
```

### Option 2: Start Servers Separately
```bash
# Terminal 1 - Django
oenv\Scripts\activate.bat
python manage.py runserver 127.0.0.1:8000

# Terminal 2 - FastAPI  
oenv\Scripts\activate.bat
python -m uvicorn fastapi_app.main:app --host 127.0.0.1 --port 8001 --reload
```

## 🔗 Access Points

- **Web Interface**: http://127.0.0.1:8000 (Django)
- **FastAPI API**: http://127.0.0.1:8001 (High-performance endpoints)
- **API Documentation**: http://127.0.0.1:8001/docs (Swagger UI)

## 🧪 Test the API

```bash
# Run the test script
python test_api.py
```

## 📊 FastAPI Endpoints

### Products
- `GET /products` - List all products with filtering
- `GET /products/{id}` - Get specific product
- `GET /products/search?q=query` - Search products
- `GET /products/featured` - Featured products
- `GET /products/trending` - Trending products

### Categories
- `GET /categories` - List all categories
- `GET /categories/{id}` - Get specific category

### Analytics
- `GET /analytics/products/stats` - Product statistics
- `GET /analytics/categories/popular` - Popular categories

## 🔄 Database Sync

If you add new products or categories in Django admin, sync them to FastAPI:

```bash
python fastapi_app/sync_database.py
```

## 💡 Usage Examples

### JavaScript (Frontend)
```javascript
// Get products from FastAPI
fetch('http://127.0.0.1:8001/products')
  .then(response => response.json())
  .then(products => console.log(products));

// Search products
fetch('http://127.0.0.1:8001/products/search?q=laptop')
  .then(response => response.json())
  .then(results => console.log(results));
```

### Python (Backend Integration)
```python
import requests

# Get product statistics
response = requests.get('http://127.0.0.1:8001/analytics/products/stats')
stats = response.json()
print(f"Total products: {stats['total_products']}")
```

## 🎯 Benefits

✅ **High Performance**: FastAPI is 3-5x faster than Django REST Framework
✅ **Async Support**: Handle many concurrent requests
✅ **Auto Documentation**: Swagger UI at `/docs`
✅ **Type Safety**: Pydantic models with validation
✅ **Easy Integration**: Works alongside your existing Django app

## 🔧 Troubleshooting

### If FastAPI won't start:
```bash
# Check if packages are installed
oenv\Scripts\python.exe -c "import fastapi; print('FastAPI installed')"

# Reinstall if needed
oenv\Scripts\python.exe -m pip install fastapi uvicorn sqlalchemy
```

### If database sync fails:
```bash
# Make sure Django is working first
python manage.py runserver

# Then sync
python fastapi_app/sync_database_simple.py
```

## 📈 Next Steps

1. **Test the APIs** using the test script
2. **Explore the documentation** at http://127.0.0.1:8001/docs
3. **Integrate with mobile apps** or external services
4. **Add more endpoints** as needed
5. **Deploy to production** when ready

Your hybrid API is ready to use! 🎉
