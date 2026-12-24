from decimal import Decimal
from .models import Product
CART_SESSION_KEY = "cart"
class Cart:
    """Session-backed shopping cart; login is not needed to browse."""
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.setdefault(CART_SESSION_KEY, {})
    def add(self, product, quantity=1):
        pid = str(product.id)
        if pid in self.cart: self.cart[pid]["quantity"] += quantity
        else: self.cart[pid] = {"quantity": quantity, "price": str(product.price)}
        self.save()
    def update(self, product, quantity):
        pid = str(product.id)
        if pid in self.cart:
            if quantity <= 0: self.remove(product)
            else: self.cart[pid]["quantity"] = quantity; self.save()
    def remove(self, product):
        self.cart.pop(str(product.id), None); self.save()
    def clear(self): self.session[CART_SESSION_KEY] = {}; self.cart = self.session[CART_SESSION_KEY]; self.save()
    def save(self): self.session.modified = True
    def __iter__(self):
        products = {str(p.id): p for p in Product.objects.filter(id__in=self.cart.keys())}
        for pid, item in self.cart.items():
            product = products.get(pid)
            if product:
                price = Decimal(item["price"])
                yield {"product":product, "quantity":item["quantity"], "price":price, "subtotal":price * item["quantity"]}
    def __len__(self): return sum(item["quantity"] for item in self.cart.values())
    def get_total(self): return sum((Decimal(i["price"]) * i["quantity"] for i in self.cart.values()), Decimal("0.00"))
