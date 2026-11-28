import mimetypes
from urllib.parse import quote

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

from .imaging import shrink_image_bytes


@deconstructible
class DatabaseStorage(Storage):
    """Yuklangan rasmlarni bazada saqlaydi.

    Render'ning bepul tarifida disk vaqtinchalik: har deploy/restartda `media/` papkasi
    o'chib ketadi va rasmlar "singan" bo'lib qoladi. Baza esa doimiy, shuning uchun
    rasmlar shu yerda xavfsiz turadi.
    """

    def _model(self):
        from .models import StoredFile
        return StoredFile

    def _open(self, name, mode='rb'):
        try:
            obj = self._model().objects.get(name=name)
        except self._model().DoesNotExist:
            raise FileNotFoundError(name)
        return ContentFile(bytes(obj.content), name=name)

    def _save(self, name, content):
        content.seek(0)
        data = shrink_image_bytes(content.read(), name)
        content_type = mimetypes.guess_type(name)[0] or 'application/octet-stream'
        self._model().objects.update_or_create(
            name=name, defaults={'content': data, 'content_type': content_type, 'size': len(data)})
        return name

    def exists(self, name):
        return self._model().objects.filter(name=name).exists()

    def delete(self, name):
        if name:
            self._model().objects.filter(name=name).delete()

    def size(self, name):
        return self._model().objects.values_list('size', flat=True).get(name=name)

    def url(self, name):
        return settings.MEDIA_URL + quote(name)

    def listdir(self, path):
        return [], []
