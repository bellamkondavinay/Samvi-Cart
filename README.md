# Samvi Cart — Django E-Commerce Store

A learning-ready Django storefront based on the supplied project documentation. Includes product categories and search, a session-based shopping cart, signup/login/logout, checkout, customer order history, staff reporting, Django admin, and demo-data commands.

## Requirements
- Python 3.10 or newer
- VS Code (recommended) and its Python extension

## Run in VS Code (Windows)
1. Extract the ZIP and open the `ecommerce_project` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Or use Command Prompt: `venv\Scripts\activate.bat`.
4. Install packages:

   ```bash
   python -m pip install -r requirements.txt
   ```
5. Create database tables and sample products:

   ```bash
   python manage.py migrate
   python manage.py seed_groups
   python manage.py seed_products
   ```
6. Create an admin account:

   ```bash
   python manage.py createsuperuser
   ```
7. Start the site:

   ```bash
   python manage.py runserver
   ```
8. Open http://127.0.0.1:8000/ in your browser.

## Main URLs
- `/` product catalog
- `/cart/` shopping cart
- `/checkout/` checkout (login required)
- `/orders/` own orders; staff can see all orders
- `/reports/staff/` staff-only report
- `/admin/` Django administration
- `/signup/`, `/login/`, `/logout/` account actions

## Add products
Use `/admin/`, sign in with the superuser created above, and add Categories and Products. The `seed_products` command creates eight sample products and attaches the bundled demo images from `media/products/`. Run it after `migrate`. It also fills in images for these demo products if they already exist and have no image; it does not overwrite images you uploaded yourself.

## Notes
- This is a local learning/demo project. It does not integrate a real payment gateway or send email; Django's console email backend is configured.
- `DEBUG=True` and the development secret key are for local use only. Do not deploy these settings publicly.
- The database is SQLite and is created automatically after `migrate`.


## Expanded 1,900-product Samvi Cart catalogue

Run the following after installing requirements:

```powershell
python manage.py migrate
python manage.py seed_catalog
python manage.py fetch_product_images
python manage.py runserver
```

The catalogue command creates 19 departments with up to 100 products in each (1,900 products total). It is safe to rerun and will not duplicate the seeded products.

## Real product and category photographs

Samvi Cart no longer generates or uses SVG product illustrations. Run `python manage.py fetch_product_images` after seeding to search Wikimedia Commons for real photographs, download distinct image files into `media/products/commons/`, and attach one unique image to each product where a suitable licensed image is available. The importer records the Commons file, creator, license, license URL and source page in `media/product_image_credits.csv`.

The importer searches for each product and then falls back to its category if it cannot find a matching photo. Commons does not contain a suitable photograph for every commercial SKU, so some products may remain without an image; rerun the command later or add a genuine product photo in Django Admin. The `--limit 10` option is available for a small test run. Use `--overwrite` to replace existing product images.

The image importer needs an internet connection when you run it. Wikimedia Commons images have individual reuse conditions; keep the generated attribution CSV with the project and review each image's license before deploying the shop commercially.

## Storefront features
- Responsive editorial-style storefront, category discovery, product cards, polished spacing, borders, hover states and mobile layout.
- Brand, minimum-price and maximum-price filters, search and sorting.
- Signup, login, logout, shopping cart, authenticated checkout and customer order history.
- Unique public order references (`SF-...`) and progress stages: processing, packed, shipped, out for delivery and delivered. Staff can update statuses in Django Admin.

## Notes
- This is a local learning/demo project. It does not integrate a real payment gateway or send email; Django's console email backend is configured.
- `DEBUG=True` and the development secret key are for local use only. Do not deploy these settings publicly.
- The database is SQLite and is created automatically after `migrate`.


## Samvi Cart homepage update
The homepage displays every category as a separate horizontal product shelf, with up to 10 active products per category. Selecting a category opens that department with up to 10 products. This does not delete or reduce products already stored in your database. The project retains signup/login, session cart, authenticated checkout, order history, unique SF order IDs and staff-managed delivery status tracking.

Product photos: local uploaded photos are used first. Where a product has no local photo, the homepage attempts a relevant remote photo fallback. For more reliable licensed photos, run `python manage.py fetch_product_images --limit 20` first, then run the full importer when ready; availability and Commons rate limits vary. Review `media/product_image_credits.csv` for attribution.


## Homepage update
The homepage now displays category shelves directly, with up to 10 active products per category and a maximum of 19 categories (190 products). Each product card includes its image, name, price, Add to Cart, and Buy Now actions. Buy Now adds the item and proceeds to checkout. Existing database contents are not included in this source ZIP; keep your current `db.sqlite3` and media files when replacing project source files.
