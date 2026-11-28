from django import template

from ..models import UserStats

register = template.Library()


@register.inclusion_tag('universe/_level.html', takes_context=True)
def level_badge(context, user, compact=False):
    lang = context.get('lang', 'uz')
    if not getattr(user, 'is_authenticated', False):
        return {'s': None, 'lang': lang}
    stats = UserStats.objects.filter(user=user).first() or UserStats(user=user)
    return {'s': stats, 'compact': compact, 'lang': lang}
