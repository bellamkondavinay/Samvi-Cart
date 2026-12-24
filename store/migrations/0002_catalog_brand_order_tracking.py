import uuid
from django.db import migrations, models


def assign_order_numbers(apps, schema_editor):
    Order = apps.get_model('store', 'Order')
    for order in Order.objects.filter(order_number=''):
        order.order_number = 'SF-' + uuid.uuid4().hex[:12].upper()
        order.save(update_fields=['order_number'])


class Migration(migrations.Migration):
    dependencies = [('store', '0001_initial')]
    operations = [
        migrations.AddField(model_name='product', name='brand', field=models.CharField(blank=True, db_index=True, max_length=100)),
        migrations.AddField(model_name='order', name='order_number', field=models.CharField(blank=True, db_index=True, max_length=24, null=True, unique=True)),
        migrations.RunPython(assign_order_numbers, migrations.RunPython.noop),
        migrations.AlterField(model_name='order', name='order_number', field=models.CharField(blank=True, db_index=True, max_length=24, unique=True)),
        migrations.AlterField(model_name='order', name='status', field=models.CharField(choices=[('PENDING', 'Pending'), ('PAID', 'Confirmed'), ('PROCESSING', 'Processing'), ('PACKED', 'Packed'), ('SHIPPED', 'Shipped'), ('OUT_FOR_DELIVERY', 'Out for delivery'), ('DELIVERED', 'Delivered'), ('CANCELLED', 'Cancelled')], default='PENDING', max_length=20)),
    ]
