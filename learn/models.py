from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

DEFAULT_TAGS = [
    ('word', "So'z yodlash"),
    ('note', 'Grammatika'),
    ('note', 'Qoidalar'),
    ('note', 'Iboralar'),
    ('note', 'Eslatmalar'),
    ('note', "Shaxsiy ma'lumot"),
]

STICKER_COLORS = [
    ('pink', 'Pushti'), ('yellow', 'Sariq'), ('green', 'Yashil'), ('blue', "Ko'k"),
    ('purple', 'Binafsha'), ('orange', "To'q sariq"), ('white', 'Oq'),
]
STICKER_FONTS = [
    ('sans', 'Oddiy'), ('serif', 'Serif'), ('hand', "Qo'lyozma"),
    ('mono', 'Mono'), ('round', 'Yumaloq'), ('display', 'Sarlavha'),
]
TEST_MODES = [('choice', 'Variantli'), ('written', 'Yozma')]


class Language(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_languages')
    name = models.CharField('Til nomi', max_length=40)
    flag = models.CharField('Bayroq', max_length=16, default='🌐')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']
        unique_together = ('user', 'name')

    def __str__(self):
        return f'{self.flag} {self.name}'


class Tag(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_tags')
    name = models.CharField('Teg', max_length=40)
    kind = models.CharField(max_length=8, choices=[('word', "So'z"), ('note', 'Ma’lumot')], default='note')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']
        unique_together = ('user', 'name')

    def __str__(self):
        return self.name


class WordCard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_words')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='words')
    word = models.CharField("So'z", max_length=200)
    translation = models.CharField('Tarjima', max_length=300)
    note = models.TextField('Izoh', blank=True)
    example = models.TextField('Misol', blank=True)
    learned = models.BooleanField('Yodlangan', default=False)
    correct_count = models.PositiveIntegerField(default=0)
    wrong_count = models.PositiveIntegerField(default=0)
    streak = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.word} — {self.translation}'


class Note(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_notes')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='notes')
    tag = models.ForeignKey(Tag, on_delete=models.SET_NULL, null=True, blank=True, related_name='notes')
    title = models.CharField('Sarlavha', max_length=200, blank=True)
    text = models.TextField('Matn')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.title or self.text[:40]


class TestResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_tests')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='tests')
    mode = models.CharField(max_length=8, choices=TEST_MODES, default='choice')
    total = models.PositiveSmallIntegerField(default=0)
    answered = models.PositiveSmallIntegerField(default=0)
    correct = models.PositiveSmallIntegerField(default=0)
    seconds = models.PositiveIntegerField(default=0)
    finished = models.BooleanField(default=False)
    details = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at', '-id']

    @property
    def wrong(self):
        return max(0, self.total - self.correct)


class Sticker(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_stickers')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='stickers')
    color = models.CharField('Rang', max_length=8, choices=STICKER_COLORS, default='yellow')
    image = models.ImageField('Rasm', upload_to='stickers/', blank=True)
    text = models.TextField('Matn', max_length=300, blank=True)
    font = models.CharField('Shrift', max_length=8, choices=STICKER_FONTS, default='sans')
    text_color = models.CharField('Matn rangi', max_length=7, default='#2b2140')
    font_size = models.PositiveSmallIntegerField("Matn o'lchami", default=22)
    text_x = models.PositiveSmallIntegerField(default=50)
    text_y = models.PositiveSmallIntegerField(default=50)
    tilt = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']


class StudyTime(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_study')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, null=True, blank=True, related_name='study')
    date = models.DateField()
    seconds = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('user', 'language', 'date')


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learn_notifications')
    text = models.CharField(max_length=200)
    url = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']
