from .choices import THEMES
from .i18n import LANGS, get_prefs


def site_prefs(request):
    prefs = get_prefs(request)
    return {'lang': prefs['lang'], 'theme': prefs['theme'], 'LANGS': LANGS, 'THEMES': THEMES}
