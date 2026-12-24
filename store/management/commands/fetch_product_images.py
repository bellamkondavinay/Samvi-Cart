"""Fetch distinct, freely licensed product/category photographs from Wikimedia Commons.

Run after seed_catalog. Each product receives a different Commons file where available.
Credits and license URLs are written to media/product_image_credits.csv.
"""
import csv
import json
import mimetypes
import re
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.management.base import BaseCommand
from store.models import Product

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "ShopfrontDemo/1.0 (product image import; educational storefront)"}


def api_search(query):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": query, "gsrnamespace": 6, "gsrlimit": 12,
        "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 900,
    }
    req = Request(API + "?" + urlencode(params), headers=HEADERS)
    with urlopen(req, timeout=35) as response:
        data = json.loads(response.read().decode("utf-8"))
    pages = list(data.get("query", {}).get("pages", {}).values())
    pages.sort(key=lambda p: p.get("index", 9999))
    return pages


class Command(BaseCommand):
    help = "Download unique, freely licensed product photos from Wikimedia Commons"

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=0, help="Limit products for a test run")
        parser.add_argument("--delay", type=float, default=0.15, help="Delay between Commons requests")
        parser.add_argument("--overwrite", action="store_true", help="Replace existing product photos")

    def handle(self, *args, **opts):
        media_root = Path(settings.MEDIA_ROOT)
        target = media_root / "products" / "commons"
        target.mkdir(parents=True, exist_ok=True)
        qs = Product.objects.filter(is_active=True).select_related("category").order_by("category__name", "name")
        if not opts["overwrite"]:
            qs = qs.filter(image__isnull=True) | qs.filter(image="")
        if opts["limit"]:
            qs = qs[:opts["limit"]]
        products = list(qs)
        used_titles = set()
        credits_path = media_root / "product_image_credits.csv"
        if credits_path.exists() and not opts["overwrite"]:
            with credits_path.open(encoding="utf-8", newline="") as f:
                used_titles.update(row.get("commons_file", "") for row in csv.DictReader(f))
        saved = skipped = 0
        mode = "w" if opts["overwrite"] else "a"
        write_header = opts["overwrite"] or not credits_path.exists()
        with credits_path.open(mode, encoding="utf-8", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=["product", "category", "commons_file", "artist", "license", "license_url", "source_page"])
            if write_header:
                writer.writeheader()
            for number, product in enumerate(products, 1):
                query = f'{product.name} {product.category.name if product.category else "product"}'
                try:
                    pages = api_search(query)
                    chosen = None
                    for page in pages:
                        title = page.get("title", "")
                        info = (page.get("imageinfo") or [{}])[0]
                        mime = info.get("mime", "")
                        meta = info.get("extmetadata", {})
                        if not title or title in used_titles or not mime.startswith("image/"):
                            continue
                        if mime not in ("image/jpeg", "image/png", "image/webp"):
                            continue
                        # Commons media is reusable, but record the per-file license and attribution.
                        license_name = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "Unknown"))
                        if license_name == "Unknown":
                            continue
                        chosen = (title, info, meta, license_name)
                        break
                    if not chosen:
                        # Broader fallback still keeps every selected image unique.
                        pages = api_search(product.category.name if product.category else "consumer products")
                        for page in pages:
                            title = page.get("title", "")
                            info = (page.get("imageinfo") or [{}])[0]
                            meta = info.get("extmetadata", {})
                            mime = info.get("mime", "")
                            license_name = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "Unknown"))
                            if title and title not in used_titles and mime in ("image/jpeg", "image/png", "image/webp") and license_name != "Unknown":
                                chosen = (title, info, meta, license_name)
                                break
                    if not chosen:
                        skipped += 1
                        self.stdout.write(self.style.WARNING(f"[{number}/{len(products)}] No unique licensed image: {product.name}"))
                        continue
                    title, info, meta, license_name = chosen
                    image_url = info.get("thumburl") or info.get("url")
                    req = Request(image_url, headers=HEADERS)
                    with urlopen(req, timeout=45) as response:
                        content = response.read()
                    ext = mimetypes.guess_extension(info.get("thumbmime", info.get("mime", "image/jpeg"))) or ".jpg"
                    if ext == ".jpe": ext = ".jpg"
                    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", product.slug)[:100]
                    filename = f"{safe_name}{ext}"
                    path = target / filename
                    path.write_bytes(content)
                    product.image.name = f"products/commons/{filename}"
                    product.save(update_fields=["image"])
                    used_titles.add(title)
                    artist = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "Unknown"))
                    license_url = meta.get("LicenseUrl", {}).get("value", "")
                    writer.writerow({"product": product.name, "category": product.category.name if product.category else "", "commons_file": title, "artist": artist, "license": license_name, "license_url": license_url, "source_page": info.get("descriptionurl", "")})
                    saved += 1
                    self.stdout.write(f"[{number}/{len(products)}] Photo added: {product.name}")
                except Exception as exc:
                    skipped += 1
                    self.stderr.write(self.style.WARNING(f"Skipped {product.name}: {exc}"))
                time.sleep(max(0.1, opts["delay"]))
        self.stdout.write(self.style.SUCCESS(f"Finished: {saved} photos downloaded, {skipped} products need another image search. Credits: {credits_path}"))
