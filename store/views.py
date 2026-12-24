from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import DetailView, ListView
from .cart import Cart
from .forms import CheckoutForm, SignUpForm
from .models import Category, Order, OrderItem, Product

class SignUpView(View):
    template_name = "registration/signup.html"
    def get(self, request): return render(request, self.template_name, {"form":SignUpForm()})
    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(); login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("product_list")
        return render(request, self.template_name, {"form":form})
class CustomLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True
class CustomLogoutView(LogoutView): next_page = "login"

class ProductListView(ListView):
    model = Product
    template_name = "store/product_list.html"
    context_object_name = "products"
    paginate_by = None

    def get_queryset(self):
        # Keep the standard queryset available to shared template context.
        return Product.objects.filter(is_active=True).select_related("category")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()
        brand = self.request.GET.get("brand", "").strip()
        min_price = self.request.GET.get("min_price", "").strip()
        max_price = self.request.GET.get("max_price", "").strip()
        sort = self.request.GET.get("sort", "")

        qs = Product.objects.filter(is_active=True).select_related("category")
        if query:
            qs = qs.filter(name__icontains=query)
        if brand:
            qs = qs.filter(brand__iexact=brand)
        if min_price:
            try:
                qs = qs.filter(price__gte=Decimal(min_price))
            except Exception:
                pass
        if max_price:
            try:
                qs = qs.filter(price__lte=Decimal(max_price))
            except Exception:
                pass

        # Keep at most 10 products from each of the 19 catalogue groups,
        # but present them together in one uninterrupted homepage grid.
        if sort == "price_low":
            qs = qs.order_by("price", "name")
        elif sort == "price_high":
            qs = qs.order_by("-price", "name")
        else:
            qs = qs.order_by("category_id", "name")

        per_group = {}
        all_products = []
        for product in qs.iterator():
            group_id = product.category_id
            if per_group.get(group_id, 0) >= 10:
                continue
            per_group[group_id] = per_group.get(group_id, 0) + 1
            all_products.append(product)
            if len(per_group) >= 19 and len(all_products) >= 190:
                break

        ctx["products"] = all_products
        ctx["query"] = query
        ctx["selected_brand"] = brand
        ctx["min_price"] = min_price
        ctx["max_price"] = max_price
        ctx["sort"] = sort
        ctx["total_shown"] = len(all_products)
        ctx["total_products"] = Product.objects.filter(is_active=True).count()
        return ctx

class ProductDetailView(DetailView):
    model = Product; template_name = "store/product_detail.html"; context_object_name = "product"; slug_url_kwarg = "slug"
    def get_queryset(self): return Product.objects.filter(is_active=True)
class CartDetailView(View):
    def get(self, request): return render(request, "store/cart_detail.html", {"cart":Cart(request)})
class CartAddView(View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id, is_active=True)
        try: quantity = max(1, min(int(request.POST.get("quantity", 1)), product.stock))
        except (TypeError, ValueError): quantity = 1
        if product.stock < 1: messages.error(request, "This product is out of stock.")
        else: Cart(request).add(product, quantity); messages.success(request, f"Added {product.name} to your cart.")
        if request.POST.get("next") == "checkout" and product.stock > 0:
            return redirect("checkout")
        return redirect("cart_detail")
class CartUpdateView(View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        try: quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError): quantity = 1
        Cart(request).update(product, min(quantity, product.stock)); return redirect("cart_detail")
class CartRemoveView(View):
    def post(self, request, product_id):
        Cart(request).remove(get_object_or_404(Product, id=product_id)); messages.info(request, "Item removed from cart.")
        return redirect("cart_detail")
class CheckoutView(LoginRequiredMixin, View):
    template_name = "store/checkout.html"
    def get(self, request):
        cart = Cart(request)
        if len(cart) == 0: messages.info(request, "Your cart is empty."); return redirect("product_list")
        return render(request, self.template_name, {"cart":cart, "form":CheckoutForm()})
    def post(self, request):
        cart = Cart(request); form = CheckoutForm(request.POST)
        if len(cart) == 0: return redirect("product_list")
        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.create(customer=request.user, shipping_address=form.cleaned_data["shipping_address"], status=Order.Status.PROCESSING)
                for item in cart:
                    product = Product.objects.select_for_update().get(pk=item["product"].pk)
                    if product.stock < item["quantity"]:
                        messages.error(request, f"Not enough stock for {product.name}."); order.delete(); return redirect("cart_detail")
                    OrderItem.objects.create(order=order, product=product, quantity=item["quantity"], price=item["price"])
                    product.stock -= item["quantity"]; product.save(update_fields=["stock"])
            cart.clear(); messages.success(request, "Order placed successfully!")
            return redirect("order_detail", pk=order.pk)
        return render(request, self.template_name, {"cart":cart, "form":form})
class OrderListView(LoginRequiredMixin, ListView):
    model = Order; template_name = "store/order_list.html"; context_object_name = "orders"; paginate_by = 10
    def get_queryset(self):
        qs = Order.objects.select_related("customer").prefetch_related("items__product")
        return qs if self.request.user.is_staff else qs.filter(customer=self.request.user)
class OrderDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Order; template_name = "store/order_detail.html"; context_object_name = "order"
    def test_func(self):
        order = self.get_object(); return self.request.user.is_staff or order.customer_id == self.request.user.id
    def handle_no_permission(self):
        messages.error(self.request, "You don't have permission to view that order."); return redirect("order_list")
class StaffOrderReportView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self): return self.request.user.is_staff
    def handle_no_permission(self): messages.error(self.request, "Staff access only."); return redirect("product_list")
    def get(self, request):
        orders = Order.objects.select_related("customer").prefetch_related("items__product")
        return render(request, "store/staff_report.html", {"orders":orders})
