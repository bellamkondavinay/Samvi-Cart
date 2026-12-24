from django.contrib import admin
from .models import Category, Order, OrderItem, Product
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug"); prepopulated_fields = {"slug":("name",)}
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "is_active")
    list_filter = ("category", "is_active"); search_fields = ("name", "description")
    prepopulated_fields = {"slug":("name",)}
class OrderItemInline(admin.TabularInline):
    model = OrderItem; extra = 0; readonly_fields = ("product", "quantity", "price")
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "status", "created_at"); list_filter = ("status",); inlines = [OrderItemInline]
