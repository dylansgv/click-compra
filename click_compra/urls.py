from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from click_compra.users import views as user_views
from click_compra.products import views as product_views
from click_compra import social_views
from django.contrib.auth import views as auth_views
from django.urls import include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Auth URLs
    # Login view (keeps optional next param)
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    # Logout: use custom view that adds a flash message and redirects to login
    path('logout/', user_views.logout_view, name='logout'),
    path('register/buyer/', user_views.register_buyer, name='register_buyer'),
    path('register/seller/', user_views.register_seller, name='register_seller'),
    
    # Social login pages (personalizadas) — usan rutas distintas para no sobreescribir las URLs de allauth
    path('social/google/', social_views.google_start, name='google_start'),
    path('social/github/', social_views.github_start, name='github_start'),
    # Routes that start the OAuth flow immediately (redirect to provider)
    path('social/google/start/', social_views.google_start, name='google_start'),
    path('social/github/start/', social_views.github_start, name='github_start'),
    
    # User URLs
    path('seller/dashboard/', user_views.seller_dashboard, name='seller_dashboard'),
    path('seller/<int:seller_id>/', user_views.seller_profile, name='seller_profile'),
    path('seller/edit/', user_views.seller_profile_edit, name='seller_profile_edit'),
    path('buyer/profile/edit/', user_views.buyer_profile_edit, name='buyer_profile_edit'),
    
    # Product URLs
    path('', product_views.home, name='home'),
    path('product/<int:product_id>/', product_views.product_detail, name='product_detail'),
    path('product/add/', product_views.add_product, name='add_product'),
    path('product/<int:product_id>/edit/', product_views.edit_product, name='edit_product'),
    path('product/<int:product_id>/delete/', product_views.delete_product, name='delete_product'),
    # Cart URLs
    path('cart/', product_views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', product_views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', product_views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', product_views.checkout, name='checkout'),
    path('order/<int:order_id>/success/', product_views.order_success, name='order_success'),
    path('order/<int:order_id>/failure/', product_views.order_failure, name='order_failure'),
    path('order/<int:order_id>/pending/', product_views.order_pending, name='order_pending'),
    path('webhook/mercado-pago/', product_views.mercado_pago_webhook, name='mercado_pago_webhook'),
    # Messaging
    path('product/<int:product_id>/contact/', product_views.start_conversation, name='start_conversation'),
    path('conversations/', product_views.conversations_list, name='conversations_list'),
    path('conversations/<int:conv_id>/', product_views.conversation_detail, name='conversation_detail'),
]

# allauth URLs for social login (Google, GitHub)
urlpatterns += [
    path('accounts/', include('allauth.urls')),
]

# Ruta temporal para evitar el error de `register`
urlpatterns += [
    path('register/', product_views.home, name='register'),  # Redirige al home temporalmente
]

# Restauramos las rutas iniciales

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)