from .models import Notification
from .state import get_state


def learn_context(request):
    """Faqat /learn/ sahifalari uchun: til almashtirgich va bildirishnomalar."""
    if not request.path.startswith('/learn/') or not request.user.is_authenticated:
        return {}
    langs, active = get_state(request)
    notes = list(Notification.objects.filter(user=request.user)[:6])
    unread = Notification.objects.filter(user=request.user, is_read=False).count()
    return {'learn_languages': langs, 'learn_active': active, 'learn_notes': notes, 'learn_unread': unread}
