from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dreams', '0003_features'),
    ]

    operations = [
        migrations.AlterField(
            model_name='profile',
            name='theme',
            field=models.CharField(
                choices=[
                    ('night', '🌙 Tungi'), ('light', "☀️ Yorug'"), ('ocean', '🌊 Okean'),
                    ('forest', "🌲 O'rmon"), ('rose', '🌸 Pushti'), ('sunset', '🌅 Quyosh'),
                    ('crimson', '❤️ Qizil'), ('teal', '🧊 Firuza'),
                ],
                default='night', max_length=10, verbose_name='Mavzu',
            ),
        ),
    ]
