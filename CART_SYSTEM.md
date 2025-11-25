# Sistema de Carrito - Click&Compra

## 📋 Resumen
Se ha implementado un completo sistema de carrito de compras para el marketplace Click&Compra, permitiendo a los compradores:
- Agregar productos al carrito desde la página de detalle del producto
- Ver el carrito con los productos agregados
- Remover productos del carrito
- Proceder al checkout para completar la compra
- Visualizar el total de artículos y precio

---

## 🏗️ Estructura Implementada

### 1. **Modelos de Base de Datos** (`products/models.py`)

#### Modelo `Cart`
```python
class Cart(models.Model):
    buyer = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def get_total(self):
        return sum(item.get_subtotal() for item in self.items.all())
    
    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())
```

#### Modelo `CartItem`
```python
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('cart', 'product')
    
    def get_subtotal(self):
        return self.product.precio * self.quantity
```

**Características:**
- Relación OneToOne: Un comprador tiene un carrito
- Relación ManyToOne: Un carrito contiene múltiples productos
- Restricción `unique_together`: Impide duplicados de un mismo producto en el carrito
- Métodos de cálculo: `get_total()` y `get_item_count()` para totales

---

### 2. **Vistas de Carrito** (`products/views.py`)

#### `add_to_cart(request, product_id)`
- **Ruta:** POST `/cart/add/<product_id>/`
- **Acceso:** Solo compradores autenticados
- **Funcionalidad:** 
  - Obtiene o crea el carrito del usuario
  - Agrega o actualiza cantidad del producto
  - Redirige a `view_cart`

#### `view_cart(request)`
- **Ruta:** GET `/cart/`
- **Acceso:** Solo compradores autenticados
- **Funcionalidad:** Renderiza `cart.html` con los artículos del carrito

#### `remove_from_cart(request, item_id)`
- **Ruta:** POST `/cart/remove/<item_id>/`
- **Acceso:** Solo compradores autenticados
- **Funcionalidad:** Elimina un artículo del carrito

#### `checkout(request)`
- **Ruta:** GET `/checkout/`
- **Acceso:** Solo compradores autenticados
- **Funcionalidad:** Muestra resumen de compra y opciones de pago

---

### 3. **Rutas URL** (`urls.py`)

```python
path('cart/', product_views.view_cart, name='view_cart'),
path('cart/add/<int:product_id>/', product_views.add_to_cart, name='add_to_cart'),
path('cart/remove/<int:item_id>/', product_views.remove_from_cart, name='remove_from_cart'),
path('checkout/', product_views.checkout, name='checkout'),
```

---

### 4. **Plantillas**

#### `templates/products/cart.html`
Características:
- ✅ Tabla responsive con productos del carrito
- ✅ Información de vendedor para cada producto
- ✅ Botón para remover artículos
- ✅ Resumen lateral con subtotal e información importante
- ✅ Botones de "Continuar Comprando" e "Ir al Checkout"
- ✅ Alerta si el carrito está vacío
- ✅ Diseño en paleta crema (#F5E6D3, #E5D4B8, #8B7355)

#### `templates/products/checkout.html`
Características:
- ✅ Resumen de todos los productos en el carrito
- ✅ Información de envío a acordar con vendedor
- ✅ Total a pagar prominentemente mostrado
- ✅ Método de pago con Mercado Pago
- ✅ Información de seguridad y protección
- ✅ Mensaje informativo sobre coordinación de envío
- ✅ Botón de "Proceder al Pago" (placeholder para integración)
- ✅ Breadcrumb de navegación

---

### 5. **Actualizaciones en Plantillas Existentes**

#### `templates/base.html`
**Cambios:**
- ✅ Agregado Bootstrap Icons CDN (`<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css">`)
- ✅ Icono de carrito en navbar con badge de cantidad de artículos
- ✅ Visible solo para compradores autenticados

```html
<li class="nav-item">
    <a class="nav-link position-relative" href="{% url 'view_cart' %}">
        <i class="bi bi-cart"></i> Carrito
        {% if request.user.cart.items.all.count > 0 %}
            <span class="badge bg-danger position-absolute">{{ request.user.cart.items.all.count }}</span>
        {% endif %}
    </a>
</li>
```

#### `templates/products/product_detail.html`
**Cambios:**
- ✅ Botón "Agregar al Carrito" visible solo para compradores
- ✅ Campo de cantidad (input number) antes de agregar al carrito
- ✅ Botón "Contactar Vendedor" separado y disponible para todos
- ✅ Iconos de Bootstrap para mejor UX

```html
{% if user.role == 'buyer' %}
    <form method="post" action="{% url 'add_to_cart' product.id %}">
        {% csrf_token %}
        <input type="number" name="quantity" value="1" min="1" max="100">
        <button type="submit" class="btn btn-cta">
            <i class="bi bi-cart-plus"></i> Agregar al Carrito
        </button>
    </form>
{% endif %}
```

---

### 6. **Formulario de Perfil de Vendedor** (`users/forms.py`)

#### Actualización `SellerProfileForm`
**Cambios:**
- ✅ Agregado campo `alias_mercado_pago` a la lista de fields
- ✅ Ahora los vendedores pueden editar su alias de Mercado Pago desde el panel

```python
class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = ['empresa_o_nombre', 'localidad', 'telefono', 'alias_mercado_pago', 'direccion', 'foto_perfil', 'banner', 'descripcion']
```

#### Plantilla actualizada `templates/users/seller_profile_edit.html`
- ✅ Agregado campo `alias_mercado_pago` en la sección de formulario
- ✅ Posicionado entre "Teléfono" y "Dirección" para mejor flujo

---

## 🔄 Flujo de Usuario - Comprador

1. **Navegar a Producto**
   - Comprador ve productos en `home`
   - Hace clic en producto para ver detalles

2. **Agregar al Carrito**
   - En `product_detail.html`, selecciona cantidad
   - Hace clic en "Agregar al Carrito"
   - Sistema crea o obtiene su carrito
   - Redirige a `/cart/`

3. **Ver Carrito**
   - En `/cart/` ve tabla de productos
   - Ve subtotal y total
   - Puede remover artículos
   - Badge en navbar muestra cantidad de artículos

4. **Ir a Checkout**
   - Hace clic en "Ir a Checkout"
   - Ve resumen completo de compra
   - Información sobre Mercado Pago
   - (Próximamente: integración de pago real)

5. **Después del Checkout**
   - Vendedor es notificado automáticamente
   - Se inicia contacto por mensaje privado para coordinar envío

---

## 🔄 Flujo de Usuario - Vendedor

1. **Editar Perfil**
   - Vendedor va a `/seller/edit/`
   - Completa/actualiza campo `alias_mercado_pago`
   - Guarda cambios

2. **Recibir Pedidos**
   - Cuando un comprador compra, aparece en dashboard
   - (Próximamente: panel de órdenes)

---

## 💳 Integración Mercado Pago - Próximos Pasos

### Lo que falta:
1. **Instalar SDK de Mercado Pago**
   ```bash
   pip install mercadopago
   ```

2. **Crear Modelo `Order`**
   - Almacenar pedidos completados
   - Relacionar con Cart, Buyer y Seller
   - Guardar estado de pago

3. **Integrar API de Mercado Pago**
   - Crear preference de pago
   - Redirigir a Mercado Pago
   - Manejar webhook de confirmación de pago

4. **Actualizar vistas**
   - En `checkout()`: crear preference y redirigir
   - Nueva vista para webhook de confirmación
   - Nueva vista para página de éxito/error

---

## 🎨 Diseño y Estilos

### Colores utilizados:
- **Crema Principal:** `#F5E6D3`
- **Crema Oscura:** `#E5D4B8`
- **Marrón:** `#8B7355`
- **Marrón Oscuro:** `#6B5344`
- **Blanco:** `#FFFBF7`

### Componentes reutilizables:
- `.btn-cta`: Botón de acción (marrón con hover)
- `.url-chip`: Chips para URLs (crema con hover)
- `.breadcrumb-custom`: Breadcrumbs en paleta crema
- Tablas con estilos consistentes

---

## ✅ Checklist de Implementación

- [x] Modelos `Cart` y `CartItem` creados y migrados
- [x] Vistas de carrito implementadas (add, view, remove, checkout)
- [x] Rutas URL agregadas
- [x] Plantilla `cart.html` con diseño completo
- [x] Plantilla `checkout.html` con información de pago
- [x] Actualización de `product_detail.html` con botón "Agregar al Carrito"
- [x] Icono de carrito en navbar con badge
- [x] Campo `alias_mercado_pago` editable en perfil de vendedor
- [x] Bootstrap Icons integrados
- [x] Validación de rol (solo compradores)
- [x] Mensajes de usuario al agregar/remover productos
- [x] Sistema de cantidad configurable

---

## 🚀 Próximas Iteraciones

### Corto Plazo (Priority: HIGH):
1. Integración real con Mercado Pago API
2. Modelo `Order` para tracking de pedidos
3. Panel de órdenes para vendedores
4. Histórico de compras para compradores

### Mediano Plazo (Priority: MEDIUM):
1. Cálculo de envío automático
2. Códigos de descuento/cupones
3. Reviews y ratings de productos
4. Wishlist/favoritos

### Largo Plazo (Priority: LOW):
1. Sistema de reembolsos
2. Seguimiento de envío integrado
3. Reportes para vendedores
4. Análisis de compras

---

## 📝 Notas Técnicas

- El carrito se crea automáticamente al hacer `get_or_create()`
- La restricción `unique_together` en `CartItem` previene duplicados
- Los métodos `get_total()` y `get_item_count()` calculan dinámicamente
- El acceso a carrito desde navbar usa `request.user.cart.items.all()`
- Solo compradores pueden acceder al carrito (validación en vistas)
- Mercado Pago field es totalmente opcional (para futura integración)

---

**Última actualización:** 10 de noviembre de 2025
**Estado:** Sistema de carrito completamente implementado y funcional ✅
