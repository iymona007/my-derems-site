import re

from django import forms

from .models import STICKER_COLORS, STICKER_FONTS, Language, Note, Sticker, Tag, WordCard

MAX_IMAGE_MB = 15
HEX_RE = re.compile(r'^#[0-9a-fA-F]{6}$')

FLAGS = [
    ('🇬🇧', 'English'), ('🇹🇷', 'Turkish'), ('🇷🇺', 'Russian'), ('🇩🇪', 'German'),
    ('🇫🇷', 'French'), ('🇪🇸', 'Spanish'), ('🇮🇹', 'Italian'), ('🇰🇷', 'Korean'),
    ('🇯🇵', 'Japanese'), ('🇨🇳', 'Chinese'), ('🇸🇦', 'Arabic'), ('🇺🇿', 'Uzbek'),
    ('🇵🇹', 'Portuguese'), ('🇮🇳', 'Hindi'), ('🇰🇿', 'Kazakh'), ('🇺🇦', 'Ukrainian'),
    ('🇵🇱', 'Polish'), ('🇳🇱', 'Dutch'), ('🇸🇪', 'Swedish'), ('🇬🇷', 'Greek'),
    ('🇮🇷', 'Persian'), ('🇻🇳', 'Vietnamese'), ('🇹🇭', 'Thai'), ('🌐', ''),
]


class LanguageForm(forms.ModelForm):
    class Meta:
        model = Language
        fields = ['name', 'flag']
        widgets = {
            'name': forms.TextInput(attrs={'maxlength': 40, 'placeholder': 'Masalan: English'}),
            'flag': forms.TextInput(attrs={'maxlength': 8, 'placeholder': '🇬🇧'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())
        if not name:
            raise forms.ValidationError("Til nomini yozing.")
        dup = Language.objects.filter(user=self.user, name__iexact=name)
        if self.instance.pk:
            dup = dup.exclude(pk=self.instance.pk)
        if dup.exists():
            raise forms.ValidationError("Bu til allaqachon qo'shilgan.")
        return name

    def clean_flag(self):
        flag = self.cleaned_data['flag'].strip()
        return flag or '🌐'


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'maxlength': 40, 'placeholder': 'Yangi teg nomi'})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())
        if not name:
            raise forms.ValidationError("Teg nomini yozing.")
        if Tag.objects.filter(user=self.user, name__iexact=name).exists():
            raise forms.ValidationError("Bunday teg bor.")
        return name


class WordForm(forms.ModelForm):
    class Meta:
        model = WordCard
        fields = ['word', 'translation', 'note', 'example']
        widgets = {
            'word': forms.TextInput(attrs={'maxlength': 200, 'placeholder': 'Masalan: Apple'}),
            'translation': forms.TextInput(attrs={'maxlength': 300, 'placeholder': 'Masalan: Olma'}),
            'note': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Qo\'shimcha izoh (ixtiyoriy)'}),
            'example': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Misol (ixtiyoriy)'}),
        }


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={'maxlength': 200, 'placeholder': 'Sarlavha (ixtiyoriy)'}),
            'text': forms.Textarea(attrs={'rows': 8, 'placeholder': 'Ma’lumotni yozing...'}),
        }


class StickerForm(forms.ModelForm):
    remove_image = forms.BooleanField(required=False)

    class Meta:
        model = Sticker
        fields = ['color', 'image', 'text', 'font', 'text_color', 'font_size', 'text_x', 'text_y']
        widgets = {'text': forms.Textarea(attrs={'rows': 3, 'maxlength': 300, 'placeholder': 'Sticker matni...'})}

    def clean_text_color(self):
        value = self.cleaned_data['text_color']
        if not HEX_RE.match(value):
            raise forms.ValidationError("Rang noto'g'ri.")
        return value.lower()

    def _clamp(self, name, lo, hi):
        value = self.cleaned_data[name]
        if not lo <= value <= hi:
            raise forms.ValidationError("Qiymat chegaradan tashqarida.")
        return value

    def clean_font_size(self):
        return self._clamp('font_size', 8, 48)

    def clean_text_x(self):
        return self._clamp('text_x', 0, 100)

    def clean_text_y(self):
        return self._clamp('text_y', 0, 100)

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'size') and image.size > MAX_IMAGE_MB * 1024 * 1024:
            raise forms.ValidationError("Rasm hajmi 15 MB dan oshmasligi kerak.")
        return image

    def clean(self):
        data = super().clean()
        if not (data.get('text') or data.get('image') or (self.instance.pk and self.instance.image and not data.get('remove_image'))):
            self.add_error('text', "Matn yozing yoki rasm yuklang.")
        return data
