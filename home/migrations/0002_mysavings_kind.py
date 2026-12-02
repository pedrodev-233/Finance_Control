from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='mysavings',
            name='kind',
            field=models.CharField(
                choices=[('deposit', 'Depósito'), ('withdrawal', 'Retirada')],
                default='deposit',
                max_length=10,
            ),
        ),
    ]
