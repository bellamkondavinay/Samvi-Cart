from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
class Command(BaseCommand):
    help = "Create Staff and Customers permission groups."
    def handle(self, *args, **options):
        staff, _ = Group.objects.get_or_create(name="Staff")
        customers, _ = Group.objects.get_or_create(name="Customers")
        perms = Permission.objects.filter(content_type__app_label="store")
        staff.permissions.set(perms)
        customers.permissions.set(perms.filter(codename__in=["view_product", "view_order", "add_order"]))
        self.stdout.write(self.style.SUCCESS("Groups 'Staff' and 'Customers' created/updated."))
