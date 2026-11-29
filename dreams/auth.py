from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class CaseInsensitiveModelBackend(ModelBackend):
    """Foydalanuvchi nomi katta-kichik harfga va chetdagi bo'sh joyga qaramaydi.

    Telefonda klaviatura birinchi harfni avtomatik katta qiladi ("Ali" o'rniga "ali"),
    shuning uchun ro'yxatdan o'tgan odam keyin kira olmay qolardi.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        if username is None:
            username = kwargs.get(User.USERNAME_FIELD)
        if username is None or password is None:
            return None
        username = username.strip()
        field = User.USERNAME_FIELD
        candidates = list(User._default_manager.filter(**{f'{field}__iexact': username}).order_by('pk')[:5])
        if not candidates:
            User().set_password(password)  # vaqtni tenglashtirish (foydalanuvchi bor-yo'qligi sezilmasin)
            return None
        candidates.sort(key=lambda u: getattr(u, field) != username)  # aniq moslik birinchi
        for user in candidates:
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        return None
