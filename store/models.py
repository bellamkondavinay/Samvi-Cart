from decimal import Decimal
import uuid
from django.conf import settings
from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]
    def __str__(self): return self.name

class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    brand = models.CharField(max_length=100, blank=True, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_at"]
    def __str__(self): return self.name
    def get_absolute_url(self): return reverse("product_detail", kwargs={"slug": self.slug})
    @property
    def in_stock(self): return self.stock > 0

class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Confirmed"
        PROCESSING = "PROCESSING", "Processing"
        PACKED = "PACKED", "Packed"
        SHIPPED = "SHIPPED", "Shipped"
        OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY", "Out for delivery"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"
    order_number = models.CharField(max_length=24, unique=True, blank=True, db_index=True)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    shipping_address = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-created_at"]
        permissions = [("can_mark_shipped", "Can mark order as shipped")]
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = "SF-" + uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.order_number or self.pk} - {self.customer.username}"
    @property
    def progress_step(self):
        return {"PENDING": 1, "PAID": 1, "PROCESSING": 2, "PACKED": 3, "SHIPPED": 4, "OUT_FOR_DELIVERY": 5, "DELIVERED": 6}.get(self.status, 0)
    def get_absolute_url(self): return reverse("order_detail", kwargs={"pk": self.pk})
    @property
    def total(self): return sum((item.subtotal for item in self.items.all()), Decimal("0.00"))

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    def __str__(self): return f"{self.quantity} x {self.product.name}"
    @property
    def subtotal(self): return self.price * self.quantity
