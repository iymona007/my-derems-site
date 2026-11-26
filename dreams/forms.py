from django import forms

from .models import Dream, Profile

MAX_IMAGES = 10
MAX_IMAGE_MB = 5
MAX_AVATAR_MB = 3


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


class DreamForm(forms.ModelForm):
    images = MultipleImageField(label='Rasmlar', required=False)

    class Meta:
        model = Dream
        fields = ['title', 'description', 'category', 'stage', 'mood', 'visibility']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Orzuingiz nima haqida?', 'maxlength': 120}),
            'description': forms.Textarea(attrs={'rows': 7, 'placeholder': 'Orzuingizni batafsil yozing...'}),
        }

    def __init__(self, *args, existing_count=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.existing_count = existing_count

    def clean_images(self):
        files = self.cleaned_data.get('images') or []
        for f in files:
            if f.size > MAX_IMAGE_MB * 1024 * 1024:
                raise forms.ValidationError(f"“{f.name}” hajmi {MAX_IMAGE_MB} MB dan oshmasligi kerak.")
        if self.existing_count + len(files) > MAX_IMAGES:
            raise forms.ValidationError(f"Bitta orzuga ko'pi bilan {MAX_IMAGES} ta rasm yuklash mumkin.")
        return files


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
