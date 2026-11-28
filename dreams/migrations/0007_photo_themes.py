from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dreams', '0006_storedfile'),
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
                    ('p-sea', '🌊 Dengiz'), ('p-peaks', "🏔️ Tog'lar"), ('p-woods', "🌳 Zich o'rmon"),
                    ('p-dusk', '🌇 Shom'), ('p-nebula', '🌌 Koinot'), ('p-desert', "🏜️ Cho'l"),
                ],
                default='night', max_length=10, verbose_name='Mavzu',
            ),
        ),
    ]
