from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('menu/', views.menu, name='menu'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.user_orders, name='user_orders'),
    path('api/subscribe/', views.subscribe_newsletter, name='subscribe_newsletter'),
    path('api/contact/', views.submit_contact_form, name='submit_contact_form'),
    path('api/menu/', views.api_menu, name='api_menu'),
    path('api/cart/add/', views.add_to_cart, name='add_to_cart'),
    path('api/cart/update/', views.update_cart_item, name='update_cart_item'),
    path('api/cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('api/cart/count/', views.cart_count, name='cart_count'),
    path('api/reviews/add/', views.add_product_review, name='add_product_review'),
    path('api/reviews/<int:item_id>/', views.get_product_reviews, name='get_product_reviews'),

    # authentication
    path('register/', views.register, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
]
