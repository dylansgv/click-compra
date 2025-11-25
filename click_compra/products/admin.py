from django.contrib import admin
from .models import Category, Product, Conversation, Message

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('nombre',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'vendedor', 'precio', 'stock', 'activo')
    list_filter = ('activo','categoria')

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('product','buyer','seller','updated_at')
    search_fields = ('product__nombre','buyer__username','seller__username')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation','sender','created_at','read')
    search_fields = ('sender__username','conversation__product__nombre')
