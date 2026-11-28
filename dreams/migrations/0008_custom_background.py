from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dreams', '0007_photo_themes'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='background',
            field=models.ImageField(blank=True, upload_to='backgrounds/', verbose_name='Fon rasmi'),
        ),
        migrations.AddField(
            model_name='profile',
            name='bg_palette',
            field=models.JSONField(blank=True, default=dict, verbose_name='Fon palitrasi'),
        ),
        migrations.AlterField(
            model_name='profile',
            name='theme',
            field=models.CharField(
                choices=[
                    ('night', '🌙 Tungi'), ('light', "☀️ Yorug'"), ('ocean', '🌊 Okean'),
                    ('forest', "🌲 O'rmon"), ('rose', '🌸 Pushti'), ('sunset', '🌅 Quyosh'),
                    ('crimson', '❤️ Qizil'), ('teal', '🧊 Firuza'),
                    ('p-sea', '🌊 Dengiz'), ('p-peaks', "🏔️ Tog'lar"), ('p-woods', "🌳 Zich o'rmon"),
                    ('p-dusk', '🌇 Shom'), ('p-nebula', '🌌 Koinot'), ('p-desert', "🏜️ Cho'l"),
                    ('custom', '📤 Mening rasmim'),
                ],
                default='night', max_length=10, verbose_name='Mavzu',
            ),
        ),
    ]
