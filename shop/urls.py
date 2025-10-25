from django.urls import path
from . import views

app_name = "shop"

urlpatterns = [
    path('', views.home, name='home'),
    path("shop/", views.product_list, name="product_list"),
    path("shop/category/<slug:category_slug>/", views.product_list, name="product_list_by_category"),
    path("product/<int:id>/<slug:slug>/", views.product_detail, name="product_detail"),  # Added 'product/' prefix
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("cart/remove-one/<int:product_id>/", views.cart_remove_one, name="cart_remove_one"),
    path("checkout/", views.checkout, name="checkout"),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]