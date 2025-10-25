from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages 
from shop.models import Product
from shop.ml import recommend_collaborative

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to OoO Store.')
            return redirect('shop:home')
        else:
            # Print form errors to help with debugging
            print("Form errors:", form.errors)
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile(request):
    collab_products = []
    if request.user.is_authenticated:
        collab_recs = recommend_collaborative(request.user.id, top_n=4)
        collab_products = Product.objects.filter(id__in=[rec["product_id"] for rec in collab_recs])

    return render(request, 'accounts/profile.html', {"collab_recommendations": collab_products})