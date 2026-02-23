from django.contrib import admin
from .models import Category, Product, Cart, CartItem, Order, OrderItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'available', 'created']
    list_filter = ['available', 'created', 'updated', 'category']
    list_editable = ['price', 'stock', 'available']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']
    list_per_page = 20

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created', 'updated', 'get_total_items', 'get_total_price']
    list_filter = ['created', 'updated']
    search_fields = ['user__username']
    
    def get_total_items(self, obj):
        return obj.get_total_items()
    get_total_items.short_description = 'Товаров'
    
    def get_total_price(self, obj):
        return f'{obj.get_total_price()} р.'
    get_total_price.short_description = 'Сумма'

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product', 'quantity', 'get_total_price']
    list_filter = ['cart']
    search_fields = ['product__name']
    
    def get_total_price(self, obj):
        return f'{obj.get_total_price()} р.'
    get_total_price.short_description = 'Сумма'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'first_name', 'email', 'status', 'total_price', 'created']
    list_filter = ['status', 'created', 'updated']
    search_fields = ['first_name', 'email', 'phone', 'user__username']
    list_editable = ['status']
    readonly_fields = ['total_price', 'created', 'updated']

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'price', 'quantity', 'get_total_price']
    list_filter = ['order']
    search_fields = ['product__name']
    
    def get_total_price(self, obj):
        return f'{obj.get_total_price()} р.'
    get_total_price.short_description = 'Сумма'