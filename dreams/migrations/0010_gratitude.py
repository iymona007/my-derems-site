from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('dreams', '0009_dua_categories'),
    ]

    operations = [
        migrations.CreateModel(
            name='Gratitude',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(blank=True, max_length=120, verbose_name='Sarlavha')),
                ('text', models.TextField(blank=True, verbose_name='Matn')),
                ('happened_at', models.DateTimeField(default=django.utils.timezone.now, verbose_name='Sana va vaqt')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='gratitudes', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-happened_at', '-id']},
        ),
        migrations.CreateModel(
            name='GratitudeImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='gratitude/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('gratitude', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='images', to='dreams.gratitude')),
            ],
            options={'ordering': ['id']},
        ),
    ]
