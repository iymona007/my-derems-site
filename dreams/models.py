from django.conf import settings
from django.db import models
from django.urls import reverse

from .choices import CATEGORIES, MOODS, STAGES, VISIBILITY


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField('Ism', max_length=80, blank=True)
    bio = models.TextField('Haqida', max_length=500, blank=True)
    avatar = models.ImageField('Rasm', upload_to='avatars/', blank=True)

    def __str__(self):
        return self.name or self.user.get_username()


class Dream(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dreams')
    title = models.CharField('Sarlavha', max_length=120)
    description = models.TextField('Tavsif')
    category = models.CharField('Turkum', max_length=20, choices=CATEGORIES, default='other')
    stage = models.CharField('Bosqich', max_length=20, choices=STAGES, default='idea')
    mood = models.CharField('Kayfiyat', max_length=20, choices=MOODS, default='hopeful')
    visibility = models.CharField("Kim ko'ra oladi", max_length=10, choices=VISIBILITY, default='public')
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
