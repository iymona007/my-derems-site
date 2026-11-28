import datetime

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dreams', '0002_create_profiles'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='language',
            field=models.CharField(choices=[('uz', "O'zbekcha"), ('en', 'English'), ('ru', 'Русский')], default='uz', max_length=5, verbose_name='Til'),
        ),
        migrations.AddField(
            model_name='profile',
            name='theme',
            field=models.CharField(choices=[('night', '🌙 Tungi'), ('light', "☀️ Yorug'")], default='night', max_length=10, verbose_name='Mavzu'),
        ),
        migrations.AddField(
            model_name='profile',
            name='default_visibility',
            field=models.CharField(choices=[('public', "🌍 Hamma ko'radi"), ('private', '🔒 Faqat men')], default='public', max_length=10, verbose_name="Orzular ko'rinishi (standart)"),
        ),
        migrations.AddField(
            model_name='profile',
            name='default_bismillah',
            field=models.BooleanField(default=False, verbose_name='Orzularni Bismillah bilan boshlash (standart)'),
        ),
        migrations.AddField(
            model_name='dream',
            name='custom_category',
            field=models.CharField(blank=True, max_length=40, verbose_name="Yoki o'z turkumingiz"),
        ),
        migrations.AddField(
            model_name='dream',
            name='dream_date',
            field=models.DateField(blank=True, null=True, verbose_name='Sana'),
        ),
        migrations.AddField(
            model_name='dream',
            name='bismillah',
            field=models.BooleanField(default=False, verbose_name='Bismillah bilan boshlash'),
        ),
        migrations.CreateModel(
            name='Dua',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(blank=True, max_length=120, verbose_name='Sarlavha')),
                ('arabic', models.TextField(blank=True, verbose_name='Arabcha matn')),
                ('reading', models.TextField(blank=True, verbose_name="O'qilishi")),
                ('meaning', models.TextField(blank=True, verbose_name="Ma'nosi / matni")),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='duas', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='PastEntry',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kind', models.CharField(choices=[('date', '📅 Aniq sana'), ('year', '🗓️ Butun bir yil')], default='date', max_length=10, verbose_name='Turi')),
                ('date', models.DateField(blank=True, null=True, verbose_name='Sana')),
                ('year', models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='Yil')),
                ('sort_date', models.DateField(default=datetime.date.today, editable=False)),
                ('title', models.CharField(blank=True, max_length=120, verbose_name='Sarlavha')),
                ('text', models.TextField(blank=True, verbose_name='Matn')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='past_entries', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-sort_date', '-id']},
        ),
        migrations.CreateModel(
            name='PastImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='past/%Y/%m/', verbose_name='Rasm')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('entry', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='images', to='dreams.pastentry')),
            ],
            options={'ordering': ['id']},
        ),
        migrations.CreateModel(
            name='Photo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='album/%Y/%m/', verbose_name='Rasm')),
                ('caption', models.CharField(blank=True, max_length=200, verbose_name='Tavsif')),
                ('date', models.DateField(default=datetime.date.today, verbose_name='Sana')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='photos', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-date', '-id']},
        ),
    ]
