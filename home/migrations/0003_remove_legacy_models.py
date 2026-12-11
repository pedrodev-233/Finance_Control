from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0002_mysavings_kind'),
    ]

    operations = [
        migrations.DeleteModel(
            name='Transaction',
        ),
        migrations.DeleteModel(
            name='Category',
        ),
    ]
