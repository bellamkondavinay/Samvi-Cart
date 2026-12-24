from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category, Product

# Ten product types x ten model/variant labels = 100 distinct products per category.
CATALOG = {
    "Dairy Products": ("🥛", ["Toned Milk", "Full Cream Milk", "Paneer", "Cheese", "Butter", "Ghee", "Curd", "Greek Yogurt", "Buttermilk", "Flavoured Milk"], ["Amul", "Mother Dairy", "Nandini", "Heritage", "Milky Mist", "Dodla", "Aavin", "Gowardhan", "Akshayakalpa", "Country Delight"]),
    "Mobiles": ("📱", ["5G Smartphone", "Camera Smartphone", "Gaming Smartphone", "Budget Smartphone", "Foldable Phone", "Power Bank", "Phone Case", "Screen Guard", "Fast Charger", "Wireless Charger"], ["Apple", "Samsung", "Vivo", "iQOO", "Motorola", "POCO", "Redmi", "OnePlus", "Realme", "Nothing"]),
    "Laptops & Computers": ("💻", ["Laptop", "Ultrabook", "Gaming Laptop", "Desktop PC", "Mini PC", "Monitor", "Keyboard", "Mouse", "Webcam", "Printer"], ["HP", "Dell", "Lenovo", "ASUS", "Acer", "Apple", "MSI", "Logitech", "AOC", "Canon"]),
    "Electronics & Appliances": ("🔌", ["LED Bulb", "Ceiling Fan", "Refrigerator", "Washing Machine", "Iron Box", "Mixer", "Air Conditioner", "Microwave Oven", "Water Purifier", "Vacuum Cleaner"], ["Philips", "Crompton", "Havells", "LG", "Samsung", "Whirlpool", "Godrej", "IFB", "Panasonic", "Bajaj"]),
    "Men's Fashion": ("👔", ["Casual Shirt", "Formal Shirt", "T-Shirt", "Jeans", "Trousers", "Track Pants", "Shorts", "Kurta", "Blazer", "Ethnic Wear"], ["Roadster", "U.S. Polo", "Levi's", "Peter England", "Allen Solly", "Wrogn", "Manyavar", "Flying Machine", "Bewakoof", "Van Heusen"]),
    "Women's Fashion": ("👗", ["Top", "Tunic", "Kurti", "Dress", "Jeans", "Leggings", "Skirt", "Saree", "Ethnic Set", "Bottoms"], ["Biba", "W", "Aurelia", "Libas", "Sassafras", "H&M", "Tokyo Talkies", "Global Desi", "Anouk", "DressBerry"]),
    "Shoes & Sneakers": ("👟", ["Running Shoes", "Sneakers", "Sports Shoes", "Casual Shoes", "Formal Shoes", "Flip-Flops", "Slippers", "Sandals", "Walking Shoes", "Hiking Shoes"], ["Nike", "Adidas", "Puma", "Reebok", "Skechers", "Campus", "Bata", "Asian", "Red Tape", "Woodland"]),
    "Sportswear & Gym": ("🏋️", ["Sports T-Shirt", "Gym Shorts", "Yoga Pants", "Training Jacket", "Sports Bra", "Yoga Mat", "Dumbbells", "Resistance Bands", "Treadmill", "Skipping Rope"], ["Nike", "Adidas", "Puma", "Reebok", "Decathlon", "HRX", "Boldfit", "Cultsport", "Strauss", "Nivia"]),
    "Eyewear & Accessories": ("🕶️", ["Sunglasses", "Reading Glasses", "Blue Light Glasses", "Optical Frames", "Leather Belt", "Casual Belt", "Wallet", "Tie", "Cufflinks", "Bracelet"], ["Ray-Ban", "Fastrack", "Vincent Chase", "Titan", "John Jacobs", "Police", "Vogue", "Tommy Hilfiger", "Allen Solly", "Puma"]),
    "Kids Fashion": ("🧒", ["Kids T-Shirt", "Kids Shirt", "Kids Dress", "Kids Jeans", "Kids Shorts", "School Uniform", "Kids Hoodie", "Party Wear", "Baby Romper", "Kids Sneakers"], ["Hopscotch", "Mothercare", "FirstCry", "Max", "H&M", "Allen Solly Junior", "U.S. Polo Kids", "Gini & Jony", "Pantaloons", "Babyhug"]),
    "Men's Jackets": ("🧥", ["Denim Jacket", "Bomber Jacket", "Puffer Jacket", "Leather Jacket", "Windcheater", "Hooded Jacket", "Winter Coat", "Fleece Jacket", "Riding Jacket", "Casual Jacket"], ["Levi's", "Roadster", "Wildcraft", "U.S. Polo", "Puma", "Nike", "Adidas", "Woodland", "Allen Solly", "Fort Collins"]),
    "Women's Jackets": ("🧥", ["Denim Jacket", "Bomber Jacket", "Puffer Jacket", "Leather Jacket", "Windcheater", "Hooded Jacket", "Winter Coat", "Fleece Jacket", "Longline Jacket", "Casual Jacket"], ["ONLY", "Vero Moda", "H&M", "Zara", "Sassafras", "Tokyo Talkies", "Roadster", "Biba", "Global Desi", "DressBerry"]),
    "Bags & Backpacks": ("🎒", ["Laptop Backpack", "School Backpack", "Travel Backpack", "Office Bag", "Duffel Bag", "Sling Bag", "Tote Bag", "Hiking Backpack", "Gym Bag", "Messenger Bag"], ["Skybags", "American Tourister", "Safari", "Wildcraft", "Nike", "Adidas", "Puma", "F Gear", "Gear", "Fastrack"]),
    "Watches": ("⌚", ["Analog Watch", "Digital Watch", "Smartwatch", "Chronograph Watch", "Sports Watch", "Minimal Watch", "Dress Watch", "Kids Watch", "Fitness Band", "Hybrid Watch"], ["Titan", "Fastrack", "Casio", "Timex", "Fossil", "Noise", "boAt", "Fire-Boltt", "Samsung", "Garmin"]),
    "Fertilizers & Gardening": ("🌱", ["Organic Compost", "Vermicompost", "NPK Fertilizer", "Seaweed Fertilizer", "Neem Cake", "Potting Mix", "Garden Soil", "Plant Food", "Bio Fertilizer", "Micronutrient Mix"], ["IFFCO", "Ugaoo", "TrustBasket", "Multiplex", "Tata Rallis", "KRIBHCO", "Greenway", "Garden Genie", "Organic India", "Plantigo"]),
    "Home Essentials": ("🏡", ["Bedsheet", "Pillow", "Blanket", "Curtains", "Floor Mat", "Storage Box", "Laundry Basket", "Wall Clock", "Table Lamp", "Cleaning Set"], ["Home Centre", "IKEA", "D'Decor", "Spaces", "Wakefit", "Solimo", "Amazon Basics", "Story@Home", "Cello", "Nilkamal"]),
    "Kitchen Essentials": ("🍳", ["Frying Pan", "Cookware Set", "Pressure Cooker", "Knife Set", "Dinner Set", "Water Bottle", "Lunch Box", "Storage Jars", "Cutting Board", "Kitchen Scale"], ["Prestige", "Pigeon", "Wonderchef", "Butterfly", "Hawkins", "Cello", "Milton", "Borosil", "Solimo", "Vinod"]),
    "Grocery & Food": ("🛒", ["Basmati Rice", "Wheat Flour", "Toor Dal", "Chana Dal", "Oats", "Breakfast Cereal", "Tea", "Coffee", "Dry Fruits", "Spice Mix"], ["Tata", "Aashirvaad", "Fortune", "India Gate", "Patanjali", "Dawat", "MTR", "24 Mantra", "Saffola", "Catch"]),
    "Beauty & Personal Care": ("🧴", ["Face Wash", "Moisturizer", "Sunscreen", "Shampoo", "Conditioner", "Lipstick", "Perfume", "Body Lotion", "Face Serum", "Body Wash"], ["Lakme", "Mamaearth", "Minimalist", "Cetaphil", "Nivea", "Maybelline", "L'Oreal", "Plum", "Dove", "The Derma Co"]),
    "Sports & Fitness Equipment": ("🏅", ["Cricket Bat", "Football", "Badminton Racket", "Tennis Racket", "Yoga Mat", "Dumbbells", "Resistance Bands", "Treadmill", "Skipping Rope", "Cycling Helmet"], ["Cosco", "Nivia", "Yonex", "SG", "Kookaburra", "Decathlon", "Strauss", "Boldfit", "Cockatoo", "Vector X"]),
}


class Command(BaseCommand):
    help = "Create 100 demo products in each of the 19 shop categories (1,900 total). Safe to rerun."

    def handle(self, *args, **options):
        total_created = 0
        summary = []
        for category_name, (emoji, product_types, brands) in CATALOG.items():
            category, _ = Category.objects.get_or_create(
                slug=slugify(category_name), defaults={"name": category_name}
            )
            # Keep existing products and fill the category up to 100.
            existing = Product.objects.filter(category=category).count()
            created_here = 0
            for brand in brands:
                for product_type in product_types:
                    if existing + created_here >= 100:
                        break
                    name = f"{brand} {product_type}"
                    slug = slugify(name)
                    if Product.objects.filter(slug=slug).exists():
                        continue
                    # Stable, varied INR prices based on the product name.
                    seed = sum(ord(ch) for ch in name)
                    price = Decimal(199 + (seed * 37) % 49901).quantize(Decimal("0.01"))
                    product = Product.objects.create(
                        name=name,
                        slug=slug,
                        brand=brand,
                        category=category,
                        price=price,
                        stock=5 + seed % 96,
                        description=(
                            f"{name} from {brand}. Explore quality, value and everyday convenience. "
                            "Product details and availability can be managed by the store administrator."
                        ),
                        is_active=True,
                    )
                    if not product.brand:
                        product.brand = product.name.split(" ")[0]
                    product.save(update_fields=["brand"])
                    created_here += 1
                if existing + created_here >= 100:
                    break
            # Also assign an individual illustration to any earlier products that lack one.
            for product in Product.objects.filter(category=category).order_by("slug"):
                if not product.brand:
                    product.brand = product.name.split(" ")[0]
                    product.save(update_fields=["brand"])
            total_created += created_here
            final_count = Product.objects.filter(category=category).count()
            summary.append((category_name, final_count, created_here))
        self.stdout.write(self.style.SUCCESS(f"Created {total_created} products."))
        for name, count, made in summary:
            self.stdout.write(f"{name}: {count} total ({made} added this run)")
        self.stdout.write(self.style.SUCCESS("Catalog seeding complete. Run this command again safely; it will not duplicate products."))
