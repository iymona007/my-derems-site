from django.contrib import admin

from .models import Language, Note, Notification, Sticker, StudyTime, Tag, TestResult, WordCard

for model in (Language, Tag, WordCard, Note, TestResult, Sticker, StudyTime, Notification):
    admin.site.register(model)
