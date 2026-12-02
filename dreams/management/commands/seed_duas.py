from django.core.management.base import BaseCommand

from dreams.dua_seed import ensure_presets
from dreams.duas import PRESETS


class Command(BaseCommand):
    help = "Oldindan tayyor duolarni (12 kategoriya) bazaga yozadi/yangilaydi."

    def handle(self, *args, **options):
        ensure_presets(force=True)
        self.stdout.write(self.style.SUCCESS(f"Duolar tayyor: {len(PRESETS)} ta"))
