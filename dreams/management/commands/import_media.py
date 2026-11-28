import mimetypes

from django.conf import settings
from django.core.management.base import BaseCommand

from dreams.models import StoredFile


class Command(BaseCommand):
    help = "media/ papkasidagi eski rasmlarni bazaga ko'chiradi (rasmlar baza orqali beriladi)."

    def handle(self, *args, **options):
        root = settings.MEDIA_ROOT
        added = 0
        if root.is_dir():
            for path in root.rglob('*'):
                if not path.is_file():
                    continue
                name = path.relative_to(root).as_posix()
                data = path.read_bytes()
                _, created = StoredFile.objects.get_or_create(name=name, defaults={
                    'content': data, 'size': len(data),
                    'content_type': mimetypes.guess_type(name)[0] or 'application/octet-stream',
                })
                added += int(created)
        self.stdout.write(self.style.SUCCESS(f"Ko'chirildi: {added} ta fayl"))
