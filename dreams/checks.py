from django.conf import settings
from django.core.checks import Warning, register


def db_is_ephemeral():
    """Render'da SQLite ishlatilyaptimi (disk vaqtinchalik — ma'lumotlar yo'qoladi)."""
    engine = settings.DATABASES['default']['ENGINE']
    return bool(getattr(settings, 'ON_RENDER', False)) and 'sqlite' in engine


@register()
def persistent_database(app_configs, **kwargs):
    if db_is_ephemeral():
        return [Warning(
            "Render'da SQLite ishlatilyapti: disk vaqtinchalik, foydalanuvchilar va barcha ma'lumotlar "
            "har restart/deploydan keyin yo'qoladi. Render'da PostgreSQL yarating va DATABASE_URL ni ulang.",
            id='dreams.W001')]
    return []
