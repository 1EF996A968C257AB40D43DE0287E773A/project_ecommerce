from django.shortcuts import render,redirect, get_object_or_404
from . models import *
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q

def home(request):
    return render(request,"shop/index.html")

def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        terms = request.POST.get('terms')
        
        # Validation
        if password1 != password2:
            messages.error(request, "Passwords do not match!")
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('register')
        
        if len(password1) < 8:
            messages.error(request, "Password must be at least 8 characters!")
            return redirect('register')
        
        if not terms:
            messages.error(request, "Please accept the terms and conditions!")
            return redirect('register')
        
        # Create user
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name
            )
            user.save()
            
            # Log the user in
            login(request, user)
            messages.success(request, f"Welcome {first_name}! Your account has been created successfully.")
            return redirect('home')
            
        except Exception as e:
            messages.error(request, "An error occurred during registration. Please try again.")
            return redirect('register')
    
    return render(request,"shop/register.html")

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('login')
    
    return render(request, "shop/login.html")

def logout_view(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('home')

def collections(request):
    category=Category.objects.filter(status=0)
    return render(request,"shop/collections.html",{"category":category})

def Collectionsview(request,name):
    if(Category.objects.filter(name=name,status=0)):
         products=Product.objects.filter(Category__name=name)
         return render(request,"shop/products/collections.html",{"products":products, "category_name":name}) 
    else:
        messages.warning(request,"no such category found")
        return redirect("collections")

def search_products(request):
    """Search products by name, description, or vendor"""
    query = request.GET.get('q', '')
    filter_type = request.GET.get('filter', 'all')  # all, cart, favorites
    
    # Base queryset - only active products
    products = Product.objects.filter(status=0)
    
    # Apply search query
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(vendor__icontains=query)
        )
    
    # Apply filters based on user lists
    if request.user.is_authenticated:
        if filter_type == 'cart':
            # Filter products that are in user's cart
            products = products.filter(cart__user=request.user)
        elif filter_type == 'favorites':
            # Filter products that are in user's favorites
            products = products.filter(favorite__user=request.user)
    
    context = {
        'products': products,
        'query': query,
        'filter_type': filter_type,
        'search_performed': bool(query)
    }
    
    return render(request, 'shop/products/search.html', context)

@login_required
def add_to_cart(request, product_id):
    """Add a product to the user's cart"""
    product = get_object_or_404(Product, id=product_id)
    
    # Check if product is already in cart
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f"Updated {product.name} quantity in your cart.")
    else:
        messages.success(request, f"Added {product.name} to your cart.")
    
    return redirect(request.META.get('HTTP_REFERER', 'collections'))

@login_required
def remove_from_cart(request, product_id):
    """Remove a product from the user's cart"""
    product = get_object_or_404(Product, id=product_id)
    Cart.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f"Removed {product.name} from your cart.")
    return redirect('view_cart')

@login_required
def view_cart(request):
    """Display the user's cart"""
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price for item in cart_items)
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'shop/cart.html', context)

@login_required
def add_to_favorites(request, product_id):
    """Add a product to user's favorites"""
    product = get_object_or_404(Product, id=product_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        product=product
    )
    
    if created:
        messages.success(request, f"Added {product.name} to your favorites.")
    else:
        messages.info(request, f"{product.name} is already in your favorites.")
    
    return redirect(request.META.get('HTTP_REFERER', 'collections'))

@login_required
def remove_from_favorites(request, product_id):
    """Remove a product from user's favorites"""
    product = get_object_or_404(Product, id=product_id)
    Favorite.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f"Removed {product.name} from your favorites.")
    return redirect('view_favorites')

@login_required
def view_favorites(request):
    """Display user's favorite products"""
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'shop/favorites.html', {'favorites': favorites})

def get_cart_count(request):
    """AJAX endpoint to get cart count"""
    if request.user.is_authenticated:
        count = Cart.objects.filter(user=request.user).count()
        return JsonResponse({'count': count})
    return JsonResponse({'count': 0})
