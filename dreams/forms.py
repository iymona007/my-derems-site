import datetime

from django import forms

from .choices import PAST_KINDS
from .models import Goal, Dream, Dua, Profile

MAX_IMAGES = 10
MAX_ALBUM_IMAGES = 20
MAX_GRATITUDE_IMAGES = 60
MAX_IMAGE_MB = 15
MAX_AVATAR_MB = 8

DATE_WIDGET = lambda: forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')  # noqa: E731


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """Bir nechta rasmni bir vaqtda yuklash uchun maydon."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput(attrs={'multiple': True, 'accept': 'image/*'}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if not isinstance(data, (list, tuple)):
            data = [data]
        files = []
        for item in data:
            cleaned = single_clean(item, initial)
            if cleaned:
                files.append(cleaned)
        return files


def check_sizes(files, limit_count, existing=0):
    for f in files:
        if f.size > MAX_IMAGE_MB * 1024 * 1024:
            raise forms.ValidationError(f"“{f.name}” hajmi {MAX_IMAGE_MB} MB dan oshmasligi kerak.")
    if existing + len(files) > limit_count:
        raise forms.ValidationError(f"Ko'pi bilan {limit_count} ta rasm yuklash mumkin.")
    return files


class DreamForm(forms.ModelForm):
    images = MultipleImageField(label='Rasmlar', required=False)

    class Meta:
        model = Dream
        fields = ['title', 'description', 'category', 'custom_category', 'stage', 'mood',
                  'visibility', 'dream_date', 'bismillah']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Orzuingiz nima haqida?', 'maxlength': 120}),
            'description': forms.Textarea(attrs={'rows': 8, 'placeholder': 'Orzuingizni batafsil yozing...'}),
            'custom_category': forms.TextInput(attrs={'placeholder': "Masalan: Haj, Kitob, Mashina...", 'maxlength': 40}),
            'dream_date': DATE_WIDGET(),
        }

    def __init__(self, *args, existing_count=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.existing_count = existing_count

    def clean_custom_category(self):
        return ' '.join(self.cleaned_data.get('custom_category', '').split())[:40]

    def clean_images(self):
        return check_sizes(self.cleaned_data.get('images') or [], MAX_IMAGES, self.existing_count)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['name', 'bio', 'avatar']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Ismingiz'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': "O'zingiz haqingizda qisqacha..."}),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'content_type') and avatar.size > MAX_AVATAR_MB * 1024 * 1024:
            raise forms.ValidationError(f"Rasm hajmi {MAX_AVATAR_MB} MB dan oshmasligi kerak.")
        return avatar


class SettingsForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['language', 'theme', 'default_visibility', 'default_bismillah']

    def clean_theme(self):
        theme = self.cleaned_data['theme']
        if theme == 'custom' and not (self.instance.background and self.instance.bg_palette):
            return 'night'  # rasm yuklanmagan bo'lsa, "Mening rasmim" tanlab bo'lmaydi
        return theme


class DuaForm(forms.ModelForm):
    class Meta:
        model = Dua
        fields = ['title', 'purpose', 'category', 'arabic', 'reading', 'meaning', 'source', 'is_public']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Duo nomi', 'maxlength': 120}),
            'purpose': forms.TextInput(attrs={'placeholder': 'Masalan: Istanbulga borish uchun', 'maxlength': 200}),
            'arabic': forms.Textarea(attrs={'rows': 3, 'dir': 'rtl', 'placeholder': 'Arabcha matn'}),
            'reading': forms.Textarea(attrs={'rows': 3, 'placeholder': "O'qilishi (o'zbekcha talaffuzi)"}),
            'meaning': forms.Textarea(attrs={'rows': 3, 'placeholder': "Duoning ma'nosi"}),
            'source': forms.TextInput(attrs={'placeholder': 'Manba (ixtiyoriy)', 'maxlength': 200}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].required = True
        self.fields['purpose'].required = True

    def clean_title(self):
        return ' '.join(self.cleaned_data['title'].split())

    def clean_purpose(self):
        return ' '.join(self.cleaned_data['purpose'].split())

    def clean(self):
        data = super().clean()
        if not (data.get('arabic') or data.get('meaning') or data.get('reading')):
            raise forms.ValidationError("Duo matnini yozing.")
        return data


class PastForm(forms.Form):
    kind = forms.ChoiceField(choices=PAST_KINDS, widget=forms.RadioSelect, initial='date')
    date = forms.DateField(required=False, widget=DATE_WIDGET())
    year = forms.IntegerField(required=False, min_value=1900, max_value=2100,
                              widget=forms.NumberInput(attrs={'placeholder': '2025'}))
    title = forms.CharField(required=False, max_length=120,
                            widget=forms.TextInput(attrs={'placeholder': 'Sarlavha (ixtiyoriy)'}))
    text = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 6, 'placeholder': 'Nima bo\'lgan edi? Yozing...'}))
    images = MultipleImageField(required=False)

    def clean_images(self):
        return check_sizes(self.cleaned_data.get('images') or [], MAX_IMAGES)

    def clean(self):
        data = super().clean()
        kind = data.get('kind')
        if kind == 'date' and not data.get('date'):
            self.add_error('date', "Sanani tanlang.")
        if kind == 'year' and not data.get('year'):
            self.add_error('year', "Yilni kiriting.")
        if not self.errors and not (data.get('title') or data.get('text') or data.get('images')):
            raise forms.ValidationError("Matn yozing yoki kamida bitta rasm qo'shing.")
        return data


class GratitudeForm(forms.Form):
    title = forms.CharField(required=False, max_length=120, widget=forms.TextInput(attrs={'placeholder': 'Sarlavha (ixtiyoriy)'}))
    text = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 9, 'placeholder': 'Nimaga shukr qilyapsiz? Xohlagancha yozing...'}))
    date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'), input_formats=['%H:%M', '%H:%M:%S'])
    images = MultipleImageField(required=False)

    def __init__(self, *args, existing_count=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.existing_count = existing_count

    def clean_images(self):
        return check_sizes(self.cleaned_data.get('images') or [], MAX_GRATITUDE_IMAGES, self.existing_count)

    def clean(self):
        data = super().clean()
        if not self.errors and not (data.get('title') or data.get('text') or data.get('images') or self.existing_count):
            raise forms.ValidationError("Matn yozing yoki kamida bitta rasm qo'shing.")
        return data


class UploadForm(forms.Form):
    images = MultipleImageField(required=False)
    caption = forms.CharField(required=False, max_length=200,
                              widget=forms.TextInput(attrs={'placeholder': 'Umumiy tavsif (ixtiyoriy)'}))
    date = forms.DateField(required=False, widget=DATE_WIDGET())

    def clean_images(self):
        files = check_sizes(self.cleaned_data.get('images') or [], MAX_ALBUM_IMAGES)
        if not files:
            raise forms.ValidationError("Kamida bitta rasm tanlang.")
        return files


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'text', 'deadline', 'image']
        widgets = {'deadline': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
                   'text': forms.Textarea(attrs={'rows': 5})}

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and 'image' in self.files:
            check_sizes([image], 1)
        return image
