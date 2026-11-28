from django.conf import settings
from django.http import Http404, HttpResponse
from django.views.static import serve

from .models import StoredFile


def media_file(request, path):
    """/media/... — rasmni bazadan beradi (eski, diskdagi fayllar bo'lsa, undan)."""
    row = StoredFile.objects.filter(name=path).values_list('content', 'content_type').first()
    if row is None:
        if settings.MEDIA_ROOT and (settings.MEDIA_ROOT / path).is_file():
            return serve(request, path, document_root=settings.MEDIA_ROOT)
        raise Http404
    content, content_type = row
    response = HttpResponse(bytes(content), content_type=content_type)
    response['Cache-Control'] = 'public, max-age=86400'
    return response
