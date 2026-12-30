from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('menu/', views.menu_view, name='menu'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('location/', views.location_view, name='location'),
    path('help/', views.help_view, name='help'),
    path('reviews/', views.reviews_view, name='reviews'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:item_id>/', views.cart_add_view, name='cart_add'),
    path('cart/update/<int:item_id>/', views.cart_update_view, name='cart_update'),
    path('cart/clear/', views.cart_clear_view, name='cart_clear'),
    path('cart/promo/', views.cart_apply_promo_view, name='cart_promo'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.order_history_view, name='order_history'),
    path('orders/<str:order_number>/', views.order_detail_view, name='order_detail'),
    path('orders/<str:order_number>/reorder/', views.reorder_view, name='reorder'),
    path('newsletter/', views.newsletter_subscribe_view, name='newsletter'),
]
