import datetime

from django.conf import settings
from django.db import models
from django.utils import timezone

from django.urls import reverse

from .choices import CATEGORIES, LANGUAGES, MOODS, PAST_KINDS, STAGES, THEMES, VISIBILITY
from .duas import CATEGORY_CHOICES, CATEGORY_MAP


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField('Ism', max_length=80, blank=True)
    bio = models.TextField('Haqida', max_length=500, blank=True)
    avatar = models.ImageField('Rasm', upload_to='avatars/', blank=True)
    language = models.CharField('Til', max_length=5, choices=LANGUAGES, default='uz')
    theme = models.CharField('Mavzu', max_length=10, choices=THEMES, default='night')
    default_visibility = models.CharField("Orzular ko'rinishi (standart)", max_length=10, choices=VISIBILITY, default='public')
    default_bismillah = models.BooleanField("Orzularni Bismillah bilan boshlash (standart)", default=False)
    background = models.ImageField('Fon rasmi', upload_to='backgrounds/', blank=True)
    bg_palette = models.JSONField('Fon palitrasi', default=dict, blank=True)

    def __str__(self):
        return self.name or self.user.get_username()


class Dream(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dreams')
    title = models.CharField('Sarlavha', max_length=120)
    description = models.TextField('Tavsif')
    category = models.CharField('Turkum', max_length=20, choices=CATEGORIES, default='other')
    custom_category = models.CharField("Yoki o'z turkumingiz", max_length=40, blank=True)
    stage = models.CharField('Bosqich', max_length=20, choices=STAGES, default='idea')
    mood = models.CharField('Kayfiyat', max_length=20, choices=MOODS, default='hopeful')
    visibility = models.CharField("Kim ko'ra oladi", max_length=10, choices=VISIBILITY, default='public')
    dream_date = models.DateField('Sana', null=True, blank=True)
    bismillah = models.BooleanField('Bismillah bilan boshlash', default=False)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_dreams', blank=True)
    achieved_awarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('dream_detail', args=[self.pk])


class DreamImage(models.Model):
    dream = models.ForeignKey(Dream, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('Rasm', upload_to='dreams/%Y/%m/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f'Rasm #{self.pk} ({self.dream_id})'


class Comment(models.Model):
    dream = models.ForeignKey(Dream, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dream_comments')
    text = models.TextField('Izoh', max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} → {self.dream_id}'


class Dua(models.Model):
    """Duolar: oldindan tayyorlari (user=None, key bor) va foydalanuvchilar qo'shganlari."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='duas', null=True, blank=True)
    key = models.CharField(max_length=40, unique=True, null=True, blank=True)
    title = models.CharField('Duo nomi', max_length=120, blank=True)
    category = models.CharField('Kategoriya', max_length=12, choices=CATEGORY_CHOICES, default='orzu')
    purpose = models.CharField('Qaysi maqsad uchun?', max_length=200, blank=True)
    arabic = models.TextField('Arabcha matn', blank=True)
    reading = models.TextField("O'qilishi", blank=True)
    meaning = models.TextField("Ma'nosi / matni", blank=True)
    source = models.CharField('Manba', max_length=200, blank=True)
    is_public = models.BooleanField('Boshqalar ham ko‘rsin', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title or f'Duo #{self.pk}'

    @property
    def cat(self):
        return CATEGORY_MAP.get(self.category, CATEGORY_MAP['orzu'])


class DuaFavorite(models.Model):
    """Foydalanuvchining sevimli duolari."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dua_favorites')
    dua = models.ForeignKey(Dua, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'dua')
        ordering = ['-created_at']


class PastEntry(models.Model):
    """O'tmish sahifasi: aniq sana yoki butun bir yil haqidagi xotira."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='past_entries')
    kind = models.CharField('Turi', max_length=10, choices=PAST_KINDS, default='date')
    date = models.DateField('Sana', null=True, blank=True)
    year = models.PositiveSmallIntegerField('Yil', null=True, blank=True)
    sort_date = models.DateField(default=datetime.date.today, editable=False)
    title = models.CharField('Sarlavha', max_length=120, blank=True)
    text = models.TextField('Matn', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sort_date', '-id']

    def save(self, *args, **kwargs):
        if self.kind == 'year' and self.year:
            self.sort_date = datetime.date(self.year, 12, 31)
        elif self.date:
            self.sort_date = self.date
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title or f'Xotira #{self.pk}'


class PastImage(models.Model):
    entry = models.ForeignKey(PastEntry, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('Rasm', upload_to='past/%Y/%m/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']


class Photo(models.Model):
    """Albom: har bir rasm tavsif va sana bilan."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField('Rasm', upload_to='album/%Y/%m/')
    caption = models.CharField('Tavsif', max_length=200, blank=True)
    date = models.DateField('Sana', default=datetime.date.today)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return self.caption or f'Rasm #{self.pk}'


class Habit(models.Model):
    """Orzuga yetish uchun kunlik odat."""
    dream = models.ForeignKey(Dream, on_delete=models.CASCADE, related_name='habits')
    title = models.CharField('Odat', max_length=120)
    position = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['position', 'id']

    def __str__(self):
        return self.title


class HabitLog(models.Model):
    """Odat shu kuni bajarildi (done=True) yoki bajarilmadi (done=False)."""
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='logs')
    date = models.DateField()
    done = models.BooleanField()

    class Meta:
        unique_together = ('habit', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.habit_id} {self.date} {'✓' if self.done else '✗'}"


class StoredFile(models.Model):
    """Yuklangan rasm baytlari (qarang: dreams/storage.py)."""
    name = models.CharField(max_length=500, unique=True)
    content = models.BinaryField()
    content_type = models.CharField(max_length=100, default='application/octet-stream')
    size = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Gratitude(models.Model):
    """Shukurlar: xohlagancha matn va rasm, aniq yil-oy-kun-soat bilan (faqat egasiga ko'rinadi)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='gratitudes')
    title = models.CharField('Sarlavha', max_length=120, blank=True)
    text = models.TextField('Matn', blank=True)
    happened_at = models.DateTimeField('Sana va vaqt', default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-happened_at', '-id']

    def __str__(self):
        return self.title or (self.text[:40] if self.text else f'Shukr #{self.pk}')


class GratitudeImage(models.Model):
    gratitude = models.ForeignKey(Gratitude, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='gratitude/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']


class GoalStep(models.Model):
    goal = models.ForeignKey('Goal', on_delete=models.CASCADE, related_name='steps')
    text = models.CharField('Qadam', max_length=200)
    done = models.BooleanField('Bajarildi', default=False)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.text


class Goal(models.Model):
    """Maqsadlar (faqat egasiga ko'rinadi)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField('Maqsad', max_length=150)
    text = models.TextField('Izoh', blank=True)
    deadline = models.DateField('Muddat', null=True, blank=True)
    image = models.ImageField('Rasm', upload_to='goals/', blank=True)
    done = models.BooleanField('Bajarildi', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['done', models.F('deadline').asc(nulls_last=True), '-id']

    def __str__(self):
        return self.title
