from django.utils import timezone

from dreams.i18n import get_prefs, tr

from .models import DEFAULT_TAGS, Language, Notification, Tag


def get_state(request):
    """(foydalanuvchi tillari, faol til) — so'rov davomida bir marta hisoblanadi."""
    cached = getattr(request, '_learn_state', None)
    if cached is not None:
        return cached
    langs, active = [], None
    if request.user.is_authenticated:
        langs = list(Language.objects.filter(user=request.user))
        wanted = request.session.get('learn_lang')
        active = next((lang for lang in langs if lang.pk == wanted), None) or (langs[0] if langs else None)
        if active and request.session.get('learn_lang') != active.pk:
            request.session['learn_lang'] = active.pk
    request._learn_state = (langs, active)
    return request._learn_state


def reset_state(request):
    request._learn_state = None


def ensure_default_tags(user):
    """Tayyor teglar (So'z yodlash, Grammatika, ...) har bir foydalanuvchi uchun bir marta yaratiladi."""
    existing = set(Tag.objects.filter(user=user).values_list('name', flat=True))
    new = [Tag(user=user, name=name, kind=kind) for kind, name in DEFAULT_TAGS if name not in existing]
    if new:
        Tag.objects.bulk_create(new)


def notify(request, text, url=''):
    """Bildirishnoma yaratadi (foydalanuvchi tilida)."""
    lang = get_prefs(request)['lang']
    Notification.objects.create(user=request.user, text=tr(text, lang)[:200], url=url)


def today():
    return timezone.localdate()
