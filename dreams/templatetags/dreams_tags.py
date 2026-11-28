from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from dreams.i18n import tr

register = template.Library()


@register.simple_tag(takes_context=True)
def t(context, text):
    """{% t "O'zbekcha matn" %} — tanlangan tilga tarjima qiladi."""
    return tr(str(text), context.get('lang', 'uz'))


@register.simple_tag(takes_context=True)
def tselect(context, field):
    """Tanlov maydonini (select) tarjima qilingan variantlar bilan chiqaradi."""
    lang = context.get('lang', 'uz')
    current = field.value()
    options = []
    for value, label in field.field.choices:
        selected = mark_safe(' selected') if str(value) == str(current) else ''
        options.append(format_html('<option value="{}"{}>{}</option>', value, selected, tr(str(label), lang)))
    return format_html('<select name="{}" id="{}">{}</select>',
                       field.html_name, field.id_for_label, mark_safe(''.join(options)))
