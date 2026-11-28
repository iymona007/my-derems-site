from urllib.parse import quote

from django.conf import settings
from django.core.exceptions import ValidationError
from django.forms import BaseForm
from django.shortcuts import render as django_render

from .choices import LANGUAGES, THEMES

LANGS = LANGUAGES
VALID_LANGS = {code for code, _ in LANGS}
VALID_THEMES = {code for code, _ in THEMES}


def get_prefs(request):
    """Foydalanuvchi tili va mavzusi (profil yoki cookie'dan)."""
    cached = getattr(request, '_site_prefs', None)
    if cached:
        return cached
    lang = request.COOKIES.get('lang')
    theme = request.COOKIES.get('theme')
    custom_css = ''
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        from .models import Profile
        from .palette import custom_theme_css
        row = Profile.objects.filter(user_id=user.pk).values('language', 'theme', 'background', 'bg_palette').first()
        if row:
            lang = row['language'] or lang
            theme = row['theme'] or theme
            if row['background'] and row['bg_palette']:
                custom_css = custom_theme_css(settings.MEDIA_URL + quote(row['background']), row['bg_palette'])
    if lang not in VALID_LANGS:
        lang = 'uz'
    if theme not in VALID_THEMES or (theme == 'custom' and not custom_css):
        theme = 'night'
    prefs = {'lang': lang, 'theme': theme, 'custom_css': custom_css}
    request._site_prefs = prefs
    return prefs


def tr(text, lang):
    """O'zbekcha matnni tanlangan tilga o'giradi (topilmasa o'zini qaytaradi)."""
    if lang == 'uz' or not text:
        return text
    from .translations import TRANSLATIONS
    row = TRANSLATIONS.get(text)
    return row.get(lang, text) if row else text


def localize_form(form, lang):
    """Forma placeholder'lari va xato xabarlarini tanlangan tilga o'giradi."""
    if lang == 'uz':
        return form
    for field in form.fields.values():
        ph = field.widget.attrs.get('placeholder')
        if ph:
            field.widget.attrs['placeholder'] = tr(ph, lang)
    if form.is_bound:
        for errors in form.errors.values():
            for err in getattr(errors, 'data', []):
                if isinstance(err, ValidationError) and not err.params and isinstance(err.message, str):
                    err.message = tr(err.message, lang)
    return form


def render(request, template, context=None, **kwargs):
    """django.shortcuts.render + formalarni tanlangan tilga o'girish."""
    lang = get_prefs(request)['lang']
    for value in (context or {}).values():
        if isinstance(value, BaseForm):
            localize_form(value, lang)
    return django_render(request, template, context, **kwargs)
