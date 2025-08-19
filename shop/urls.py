from django.urls import path
from . import views

urlpatterns=[
    path('',views.home,name="home"),
    path('home/',views.home,name="home_alt"),
    path('register/',views.register,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('collections',views.collections,name='collections'),
    path('collections/<str:name>',views.Collectionsview,name='collectionsview'),
    
    # Cart URLs
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Favorite URLs
    path('favorites/', views.view_favorites, name='view_favorites'),
    path('favorites/add/<int:product_id>/', views.add_to_favorites, name='add_to_favorites'),
    path('favorites/remove/<int:product_id>/', views.remove_from_favorites, name='remove_from_favorites'),
    
    # AJAX endpoints
    path('ajax/cart-count/', views.get_cart_count, name='get_cart_count'),
    
    # Search URL
    path('search/', views.search_products, name='search_products'),
]
