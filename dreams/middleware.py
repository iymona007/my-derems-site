from django.utils import translation

from .i18n import get_prefs


class SiteLanguageMiddleware:
    """Tanlangan tilni Django'ning o'zida ham yoqadi (xato xabarlari, parol qoidalari va h.k.)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = get_prefs(request)['lang']
        translation.activate(lang)
        request.LANGUAGE_CODE = lang
        try:
            response = self.get_response(request)
        finally:
            translation.deactivate()
        response.headers.setdefault('Content-Language', lang)
        return response
