from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

CATEGORY_CHOICES = [('sogayish', '🌸 Sog‘ayish va shifo uchun'), ('rizq', '💰 Rizq va boylik uchun'), ('ilm', '📚 Ilm va xotira uchun'), ('orzu', '✨ Orzu va maqsadlarga yetishish uchun'), ('qalb', '🕊 Qalb xotirjamligi uchun'), ('iymon', '🕌 Iymon va ibodat uchun'), ('oila', '👨\u200d👩\u200d👧 Oila va ota-ona uchun'), ('nikoh', '💍 Xayrli juft va nikoh uchun'), ('tavba', '🌙 Tavba va istig‘for uchun'), ('himoya', '🛡 Himoya uchun'), ('baxt', '🤍 Baxt va omad uchun'), ('oxirat', '🕋 Oxirat va jannat uchun')]


def keep_old_duas_public(apps, schema_editor):
    """Avval barcha duolar hammaga ko'rinardi — mavjudlari shunday qoladi."""
    Dua = apps.get_model('dreams', 'Dua')
    Dua.objects.update(is_public=True)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('dreams', '0008_custom_background'),
    ]

    operations = [
        migrations.AlterField(
            model_name='dua',
            name='user',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='duas', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='dua',
            name='key',
            field=models.CharField(blank=True, max_length=40, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='dua',
            name='category',
            field=models.CharField(choices=CATEGORY_CHOICES, default='orzu', max_length=12, verbose_name='Kategoriya'),
        ),
        migrations.AddField(
            model_name='dua',
            name='purpose',
            field=models.CharField(blank=True, max_length=200, verbose_name='Qaysi maqsad uchun?'),
        ),
        migrations.AddField(
            model_name='dua',
            name='source',
            field=models.CharField(blank=True, max_length=200, verbose_name='Manba'),
        ),
        migrations.AddField(
            model_name='dua',
            name='is_public',
            field=models.BooleanField(default=False, verbose_name='Boshqalar ham ko‘rsin'),
        ),
        migrations.RunPython(keep_old_duas_public, migrations.RunPython.noop),
        migrations.CreateModel(
            name='DuaFavorite',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('dua', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='favorites', to='dreams.dua')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dua_favorites', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at'], 'unique_together': {('user', 'dua')}},
        ),
    ]
