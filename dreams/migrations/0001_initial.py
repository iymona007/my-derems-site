import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Profile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(blank=True, max_length=80, verbose_name='Ism')),
                ('bio', models.TextField(blank=True, max_length=500, verbose_name='Haqida')),
                ('avatar', models.ImageField(blank=True, upload_to='avatars/', verbose_name='Rasm')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Dream',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120, verbose_name='Sarlavha')),
                ('description', models.TextField(verbose_name='Tavsif')),
                ('category', models.CharField(choices=[('career', '💼 Karyera'), ('travel', '✈️ Sayohat'), ('education', "🎓 Ta'lim"), ('family', '🏡 Oila'), ('health', "💪 Sog'liq"), ('creative', '🎨 Ijod'), ('business', '🚀 Biznes'), ('other', '🌟 Boshqa')], default='other', max_length=20, verbose_name='Turkum')),
                ('stage', models.CharField(choices=[('idea', "💡 G'oya"), ('planning', '🗺️ Rejalashtirish'), ('progress', '🔥 Jarayonda'), ('achieved', '🏆 Amalga oshgan')], default='idea', max_length=20, verbose_name='Bosqich')),
                ('mood', models.CharField(choices=[('hopeful', '🌈 Umidli'), ('inspired', '✨ Ilhomlangan'), ('excited', '🤩 Hayajonli'), ('calm', '🌙 Xotirjam'), ('determined', "💪 Qat'iyatli"), ('nostalgic', "🍂 Sog'inch")], default='hopeful', max_length=20, verbose_name='Kayfiyat')),
                ('visibility', models.CharField(choices=[('public', "🌍 Hamma ko'radi"), ('private', '🔒 Faqat men')], default='public', max_length=10, verbose_name="Kim ko'ra oladi")),
                ('achieved_awarded', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('likes', models.ManyToManyField(blank=True, related_name='liked_dreams', to=settings.AUTH_USER_MODEL)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dreams', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='DreamImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='dreams/%Y/%m/', verbose_name='Rasm')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('dream', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='images', to='dreams.dream')),
            ],
            options={
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Comment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.TextField(max_length=1000, verbose_name='Izoh')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('dream', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='comments', to='dreams.dream')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dream_comments', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['created_at'],
            },
        ),
    ]
