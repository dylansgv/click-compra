from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import BuyerRegistrationForm, SellerRegistrationForm, SellerProfileForm, UserProfileForm
from .models import User, SellerProfile
from click_compra.products.models import Product
from allauth.account.adapter import DefaultAccountAdapter

class CustomAccountAdapter(DefaultAccountAdapter):
    def save_user(self, request, user, form, commit=True):
        """Asigna el rol de 'buyer' al usuario recién creado."""
        user = super().save_user(request, user, form, commit=False)
        user.role = 'buyer'  # Asignar rol de comprador
        if commit:
            user.save()
        return user

def register_buyer(request):
    if request.method == 'POST':
        # aceptar archivos opcionales (foto de perfil)
        form = BuyerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Si se proporcionó una foto de perfil en los archivos, guardarla
            foto = request.FILES.get('foto_perfil')
            if foto:
                user.foto_perfil = foto
                user.save()
            login(request, user)
            return redirect('home')
    else:
        form = BuyerRegistrationForm()
    return render(request, 'users/register_buyer.html', {'form': form})

def register_seller(request):
    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('seller_dashboard')
    else:
        form = SellerRegistrationForm()
    return render(request, 'users/register_seller.html', {'form': form})

@login_required
def seller_dashboard(request):
    if request.user.role != 'seller':
        return redirect('home')
    seller_profile = SellerProfile.objects.get(user=request.user)
    # Lista de productos del vendedor para permitir editar/eliminar desde el dashboard
    q = request.GET.get('q', '')
    products_qs = Product.objects.filter(vendedor=request.user)
    if q:
        products_qs = products_qs.filter(nombre__icontains=q)

    from django.core.paginator import Paginator
    page = request.GET.get('page', 1)
    paginator = Paginator(products_qs.order_by('-fecha_creacion'), 10)
    page_obj = paginator.get_page(page)

    return render(request, 'users/seller_dashboard.html', {
        'profile': seller_profile,
        'products': page_obj,
        'q': q,
        'paginator': paginator,
    })

def seller_profile(request, seller_id):
    seller = User.objects.get(id=seller_id, role='seller')
    seller_profile = SellerProfile.objects.get(user=seller)
    return render(request, 'users/seller_profile.html', {
        'seller': seller,
        'profile': seller_profile
    })


@login_required
def seller_profile_edit(request):
    # editar el perfil del vendedor (propio)
    if request.user.role != 'seller':
        return redirect('home')
    profile = SellerProfile.objects.get(user=request.user)
    if request.method == 'POST':
        form = SellerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('seller_profile', seller_id=request.user.id)
    else:
        form = SellerProfileForm(instance=profile)
    return render(request, 'users/seller_profile_edit.html', {
        'form': form,
        'profile': profile
    })


@login_required
def buyer_profile_edit(request):
    """Editar perfil de comprador (foto de perfil)"""
    if request.user.role != 'buyer':
        return redirect('home')
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('buyer_profile_edit')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'users/buyer_profile_edit.html', {'form': form})




def logout_view(request):
    """Cerrar sesión del usuario, agregar mensaje y redirigir a login."""
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente. Vuelve a iniciar sesión cuando quieras.')
    return redirect('login')