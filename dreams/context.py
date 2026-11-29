from .checks import db_is_ephemeral
from .choices import THEMES
from .i18n import LANGS, get_prefs


def site_prefs(request):
    prefs = get_prefs(request)
    return {'lang': prefs['lang'], 'theme': prefs['theme'], 'custom_css': prefs.get('custom_css', ''), 'db_ephemeral': db_is_ephemeral(), 'LANGS': LANGS, 'THEMES': THEMES}
