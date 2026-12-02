from .duas import PRESETS
from .models import Dua


def ensure_presets(force=False):
    """Oldindan tayyor duolarni bazaga yozadi (bir marta; `seed_duas` buyrug'i yangilaydi)."""
    keys = [p['key'] for p in PRESETS]
    if not force and Dua.objects.filter(key__in=keys).count() == len(keys):
        return
    for p in PRESETS:
        Dua.objects.update_or_create(key=p['key'], defaults={
            'user': None, 'title': p['title'], 'category': p['category'], 'purpose': p.get('purpose', ''),
            'arabic': p['arabic'], 'reading': p['reading'], 'meaning': p['meaning'], 'source': p['source'],
            'is_public': True,
        })
    Dua.objects.filter(key__isnull=False).exclude(key__in=keys).delete()
