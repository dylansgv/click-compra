from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.db import models
from .models import Product, Category, Cart, CartItem, Order, OrderItem
from .forms import ProductForm
from .models import Conversation, Message
from .forms import MessageForm
from django.contrib import messages
import mercadopago
from django.conf import settings
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
import logging
import hmac
import hashlib

def home(request):
    query = request.GET.get('q')
    category = request.GET.get('category')
    products = Product.objects.filter(activo=True)
    
    if query:
        products = products.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query)
        )
    
    if category:
        products = products.filter(categoria_id=category)
    
    categories = Category.objects.all()
    
    return render(request, 'products/home.html', {
        'products': products,
        'categories': categories,
        'current_category': category,
        'query': query
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, activo=True)
    return render(request, 'products/product_detail.html', {
        'product': product
    })


@login_required
def start_conversation(request, product_id):
    product = get_object_or_404(Product, id=product_id, activo=True)
    # only buyers can start conversation with seller
    if request.user == product.vendedor:
        messages.warning(request, 'No puedes contactar a tu propio producto.')
        return redirect('product_detail', product_id=product.id)

    buyer = request.user
    seller = product.vendedor
    conv, created = Conversation.objects.get_or_create(product=product, buyer=buyer, seller=seller)
    return redirect('conversation_detail', conv_id=conv.id)


@login_required
def conversation_detail(request, conv_id):
    conv = get_object_or_404(Conversation, id=conv_id)
    # ensure user is part of conversation
    if request.user != conv.buyer and request.user != conv.seller:
        messages.error(request, 'No tienes permiso para ver esta conversación.')
        return redirect('home')

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.conversation = conv
            msg.sender = request.user
            msg.save()
            return redirect('conversation_detail', conv_id=conv.id)
    else:
        form = MessageForm()
    # mark unread messages as read for the current user
    new_msgs = conv.messages.filter(read=False).exclude(sender=request.user)
    if new_msgs.exists():
        new_msgs.update(read=True)

    messages_qs = conv.messages.order_by('created_at')
    # use a different context name to avoid colliding with Django's messages framework
    chat_messages = messages_qs
    return render(request, 'products/conversation.html', {
        'conversation': conv,
        'chat_messages': chat_messages,
        'form': form,
    })


@login_required
def conversations_list(request):
    # show conversations for the current user with search and pagination
    q = request.GET.get('q')
    convs = Conversation.objects.filter(models.Q(buyer=request.user) | models.Q(seller=request.user))
    if q:
        convs = convs.filter(product__nombre__icontains=q)
    convs = convs.order_by('-updated_at')

    from django.core.paginator import Paginator
    page = request.GET.get('page', 1)
    paginator = Paginator(convs, 10)
    page_obj = paginator.get_page(page)
    return render(request, 'products/conversations_list.html', {'conversations': page_obj, 'paginator': paginator, 'q': q})

@login_required
def add_product(request):
    if request.user.role != 'seller':
        return redirect('home')
        
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendedor = request.user
            product.save()
            messages.success(request, 'Producto agregado correctamente.')
            return redirect('seller_dashboard')
    else:
        form = ProductForm()
    
    return render(request, 'products/add_product.html', {
        'form': form
    })

@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, vendedor=request.user)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('seller_dashboard')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'products/edit_product.html', {
        'form': form,
        'product': product
    })

@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, vendedor=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Producto eliminado correctamente.')
    return redirect('seller_dashboard')


@login_required
def add_to_cart(request, product_id):
    # Solo compradores pueden agregar al carrito
    if request.user.role != 'buyer':
        messages.error(request, 'Solo los compradores pueden comprar.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id, activo=True)
    cart, created = Cart.objects.get_or_create(buyer=request.user)
    
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else 1
    if quantity < 1:
        quantity = 1
    
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    
    messages.success(request, f'{product.nombre} añadido al carrito.')
    return redirect('view_cart')


@login_required
def view_cart(request):
    if request.user.role != 'buyer':
        return redirect('home')
    
    cart, created = Cart.objects.get_or_create(buyer=request.user)
    return render(request, 'products/cart.html', {'cart': cart})


@login_required
def remove_from_cart(request, item_id):
    if request.user.role != 'buyer':
        return redirect('home')
    
    cart_item = get_object_or_404(CartItem, id=item_id, cart__buyer=request.user)
    product_name = cart_item.product.nombre
    cart_item.delete()
    messages.success(request, f'{product_name} removido del carrito.')
    return redirect('view_cart')


@login_required
def checkout(request):
    logger = logging.getLogger(__name__)
    if request.user.role != 'buyer':
        logger.warning(f'checkout: usuario {request.user.username} no es buyer (role={request.user.role})')
        return redirect('home')
    
    cart, created = Cart.objects.get_or_create(buyer=request.user)
    if not cart.items.exists():
        logger.warning(f'checkout: carrito vacío para {request.user.username}')
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('view_cart')
    
    logger.info(f'checkout: POST desde {request.user.username}, carrito con {cart.items.count()} items, total=${cart.get_total()}')
    
    if request.method == 'POST':
        # Crear orden
        order = Order.objects.create(
            buyer=request.user,
            total_price=cart.get_total()
        )
        
        # Crear items de la orden
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                seller=item.product.vendedor,
                quantity=item.quantity,
                price=item.product.precio
            )
        
        # Inicializar cliente de Mercado Pago
        try:
            sdk = mercadopago.SDK(settings.MERCADO_PAGO_ACCESS_TOKEN)
            
            # Crear preference
            # Construir URLs absolutas para back_urls y webhook
            base_url = request.build_absolute_uri('/')
            
            # Validar que base_url sea http:// o https:// (no localhost o 127.0.0.1 para producción)
            # En desarrollo, permitir localhost; en producción, requerir URL pública (ngrok, dominio real)
            webhook_url = getattr(settings, 'WEBHOOK_URL', None)
            
            preference_data = {
                "items": [
                    {
                        "title": item.product.nombre,
                        "quantity": item.quantity,
                        "currency_id": "ARS",
                        "unit_price": float(item.product.precio)
                    }
                    for item in cart.items.all()
                ],
                "back_urls": {
                    "success": request.build_absolute_uri(reverse('order_success', args=[order.id])),
                    "failure": request.build_absolute_uri(reverse('order_failure', args=[order.id])),
                    "pending": request.build_absolute_uri(reverse('order_pending', args=[order.id]))
                },
                "external_reference": str(order.id)
            }
            
            # Agregar notification_url solo si es una URL pública válida (ngrok o dominio real)
            # No incluir localhost/127.0.0.1 ya que Mercado Pago lo rechaza
            if webhook_url and 'http' in webhook_url and '127.0.0.1' not in webhook_url and 'localhost' not in webhook_url:
                preference_data['notification_url'] = webhook_url
            
            preference_response = sdk.preference().create(preference_data)

            # Manejar distintas formas de respuesta del SDK
            resp_body = None
            if isinstance(preference_response, dict):
                resp_body = preference_response.get('response') or preference_response
            else:
                resp_body = preference_response

            # Extraer id y puntos de inicio (init_point / sandbox_init_point)
            pref_id = None
            init_point = None
            try:
                if isinstance(resp_body, dict):
                    pref_id = resp_body.get('id') or resp_body.get('preference_id')
                    init_point = resp_body.get('init_point') or resp_body.get('sandbox_init_point')
                else:
                    pref_id = getattr(resp_body, 'id', None)
                    init_point = getattr(resp_body, 'init_point', None)
            except Exception:
                pref_id = None

            if not pref_id:
                # Incluir la respuesta completa para depuración
                raise ValueError(f"Preference creation failed, response missing id: {preference_response}")

            order.mercado_pago_id = str(pref_id)
            order.save()

            # Limpiar carrito
            cart.items.all().delete()

            # Redirigir a Mercado Pago si hay init_point
            if init_point:
                logger.info(f'checkout: redirección exitosa a Mercado Pago para orden #{order.id}')
                return redirect(init_point)
            else:
                logger.warning(f'checkout: init_point no obtenido para orden #{order.id}')
                messages.warning(request, 'Pago creado pero no se obtuvo init_point; revisa logs.')
                return redirect('order_pending', order_id=order.id)
        except Exception as e:
            logger.exception(f'checkout exception: {str(e)}')
            messages.error(request, f'Error al procesar el pago: {str(e)}')
            order.delete()
            return redirect('checkout')
    
    return render(request, 'products/checkout.html', {'cart': cart})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user)
    order.status = 'shipped'
    order.save()
    return render(request, 'products/order_success.html', {'order': order})


@login_required
def order_failure(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user)
    order.status = 'cancelled'
    order.save()
    messages.error(request, 'El pago no pudo ser procesado. Por favor, intenta de nuevo.')
    return render(request, 'products/order_failure.html', {'order': order})


@login_required
def order_pending(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user)
    return render(request, 'products/order_pending.html', {'order': order})


def mercado_pago_webhook(request):
    logger = logging.getLogger(__name__)
    if request.method != 'POST':
        return HttpResponse(status=405)
 
    # Verificación HMAC opcional: si se configura MERCADO_PAGO_WEBHOOK_SECRET
    secret = getattr(settings, 'MERCADO_PAGO_WEBHOOK_SECRET', None)
    if secret:
        # Buscar encabezados comunes que puedan traer la firma
        header_val = None
        # request.META contiene encabezados como HTTP_X_HUB_SIGNATURE
        for h in ('HTTP_X_HUB_SIGNATURE', 'HTTP_X_MERCADOPAGO_SIGNATURE', 'HTTP_X_MELI_SIGNATURE', 'HTTP_X_MP_SIGNATURE'):
            header_val = request.META.get(h)
            if header_val:
                break
        # Django 2.2+ expone request.headers; comprobar también por si acaso
        if not header_val and hasattr(request, 'headers'):
            for h in ('X-Hub-Signature', 'X-Mercadopago-Signature', 'X-Meli-Signature', 'X-MP-Signature'):
                header_val = request.headers.get(h)
                if header_val:
                    break

        if not header_val:
            logger.warning('Webhook: missing signature header while secret configured')
            return HttpResponse(status=403)

        # Algunos proveedores prefixan con 'sha256='
        if header_val.startswith('sha256='):
            header_val = header_val.split('=', 1)[1]

        try:
            expected = hmac.new(secret.encode('utf-8'), request.body, hashlib.sha256).hexdigest()
        except Exception:
            logger.exception('Error computing webhook HMAC')
            return HttpResponse(status=500)

        if not hmac.compare_digest(expected, header_val):
            logger.warning('Webhook: signature mismatch')
            return HttpResponse(status=403)

    try:
        import json
        data = json.loads(request.body)
    except Exception as e:
        logger.exception('Webhook: JSON parse error')
        return HttpResponse(status=400)

    # Estructura común: {"type": "payment", "data": {"id": <payment_id>}}
    topic = data.get('type') or data.get('topic')
    payload = data.get('data') or {}

    # Solo manejamos notificaciones de pago por ahora
    if topic and 'payment' in topic:
        payment_id = payload.get('id')
        if not payment_id:
            logger.warning('Webhook payment notification without id')
            return HttpResponse(status=400)

        # Intentamos verificar el pago usando el SDK si está configurado
        try:
            sdk = None
            if hasattr(settings, 'MERCADO_PAGO_ACCESS_TOKEN') and settings.MERCADO_PAGO_ACCESS_TOKEN:
                sdk = mercadopago.SDK(settings.MERCADO_PAGO_ACCESS_TOKEN)

            payment_info = None
            if sdk:
                resp = sdk.payment().get(payment_id)
                payment_info = resp.get('response')

            # Extraer campos útiles
            status = None
            external_ref = None
            preference_id = None
            if payment_info:
                status = payment_info.get('status')
                external_ref = payment_info.get('external_reference') or (payment_info.get('order') or {}).get('external_reference')
                preference_id = payment_info.get('preference_id') or (payment_info.get('preference') or {}).get('id')

            # Intentar localizar la orden por external_reference (si usamos order.id como external_reference)
            order = None
            if external_ref:
                try:
                    order = Order.objects.get(id=int(external_ref))
                except Exception:
                    order = None

            # Si no hay external_ref, intentar por preference_id guardado en Order.mercado_pago_id
            if not order and preference_id:
                try:
                    order = Order.objects.get(mercado_pago_id=str(preference_id))
                except Exception:
                    order = None

            # Si encontramos la orden, actualizar su estado según el status del pago
            if order:
                if status == 'approved' or status == 'paid':
                    order.status = 'paid'
                    order.save()
                    logger.info(f'Order {order.id} marcado como paid por webhook (payment {payment_id})')
                elif status in ('cancelled', 'rejected'):
                    order.status = 'cancelled'
                    order.save()
                    logger.info(f'Order {order.id} marcado como cancelled by webhook (payment {payment_id})')
                else:
                    order.status = 'pending'
                    order.save()
                    logger.info(f'Order {order.id} updated to pending by webhook (payment {payment_id})')

                return HttpResponse(status=200)

            # Si no localizamos la orden, devolver 200 para no repetir notificación, pero loguear
            logger.warning(f'Webhook received for payment {payment_id} but no order mapped (external_ref={external_ref}, preference_id={preference_id})')
            return HttpResponse(status=200)

        except Exception as e:
            logger.exception('Error handling Mercado Pago webhook')
            return HttpResponse(status=500)

    # Otros tipos de notificación: respondemos 200 por ahora
    return HttpResponse(status=200)