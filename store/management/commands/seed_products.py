from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Category, Product


CATEGORIES = ["Electronics", "Books", "Home & Kitchen", "Sports"]

# Product image files are bundled in media/products/.
PRODUCTS = [
    ("Wireless Headphones", "Electronics", "29.99", 50, "wireless_headphones.jpg"),
    ("Mechanical Keyboard", "Electronics", "79.99", 30, "mechanical_keyboard.jpg"),
    ("Django for Beginners", "Books", "24.99", 100, "programming_books.jpg"),
    ("Python Crash Course", "Books", "27.99", 80, "programming_books.jpg"),
    ("Stainless Steel Water Bottle", "Home & Kitchen", "14.99", 200, "water_bottle.jpg"),
    ("Non-stick Frying Pan", "Home & Kitchen", "22.50", 60, "frying_pan.jpg"),
    ("Yoga Mat", "Sports", "18.00", 120, "yoga_mat.jpg"),
    ("Adjustable Dumbbells", "Sports", "89.99", 25, "adjustable_dumbbells.jpg"),
]


class Command(BaseCommand):
    help = "Add demo categories and products with bundled product images."

    def handle(self, *args, **options):
        cats = {
            name: Category.objects.get_or_create(name=name, slug=slugify(name))[0]
            for name in CATEGORIES
        }
        created = 0
        images_added = 0

        for name, category, price, stock, image_name in PRODUCTS:
            product, made = Product.objects.get_or_create(
                slug=slugify(name),
                defaults={
                    "name": name,
                    "category": cats[category],
                    "price": price,
                    "stock": stock,
                    "description": f"A great {name.lower()} at an unbeatable price.",
                },
            )
            created += int(made)

            # Add an image to existing demo products too, without replacing
            # an image that the shop owner has already uploaded.
            image_path = Path(settings.MEDIA_ROOT) / "products" / image_name
            if not product.image and image_path.is_file():
                product.image.name = f"products/{image_name}"
                product.save(update_fields=["image"])
                images_added += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(CATEGORIES)} categories, {created} new products, "
                f"and added {images_added} product images."
            )
        )
