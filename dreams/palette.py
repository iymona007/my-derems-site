"""Yuklangan rasmdan sayt ranglarini hosil qilish (Django'siz, sof Pillow)."""
import colorsys
import io

from PIL import Image, ImageOps


def _hex(rgb):
    return '#%02x%02x%02x' % tuple(int(max(0, min(255, round(c)))) for c in rgb)


def _rgbstr(rgb):
    return ', '.join(str(int(max(0, min(255, round(c))))) for c in rgb)


def _hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return (r * 255, g * 255, b * 255)


def extract_palette(data):
    """Rasm baytlaridan palitra: aksent ranglar (eng yorqin rang), karta va yozuv ranglari."""
    im = Image.open(io.BytesIO(data))
    im = ImageOps.exif_transpose(im).convert('RGB')
    im.thumbnail((48, 48))
    px = list(im.getdata())
    n = len(px) or 1
    avg = tuple(sum(p[i] for p in px) / n for i in range(3))

    # eng yorqin (to'yingan va ochiq) rang tonini topamiz
    bins = [0.0] * 24
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > 0.22 and v > 0.30:
            bins[int(h * 24) % 24] += s * v
    smooth = [bins[i] * 2 + bins[i - 1] + bins[(i + 1) % 24] for i in range(24)]
    ah, as_, av = colorsys.rgb_to_hsv(*(c / 255 for c in avg))
    if max(smooth) > 0.5:
        hue = (smooth.index(max(smooth)) + 0.5) / 24
        sat = 0.72
    else:  # oq-qora yoki kulrang rasm
        hue, sat = (0.58 if as_ < 0.08 else ah), 0.30

    accent_a = _hsv(hue, sat, 1.0)
    shift = -0.06 if 0.02 < hue < 0.17 else 0.08  # issiq ranglarda qizil tomonga, sovuqlarda ko'k tomonga
    accent_b = _hsv(hue + shift, sat + 0.03, 0.96)
    l4 = _hsv(hue, sat * 0.62, 1.0)
    l6 = _hsv(hue, sat * 0.34, 1.0)

    # kartalar, yon panel: rasmning o'rtacha rangidan qorong'i variant
    bs = 0.12 if as_ < 0.08 else max(0.28, min(0.75, as_ * 1.1))
    return {
        'accent_a': _hex(accent_a), 'accent_b': _hex(accent_b),
        'l4': _hex(l4), 'l6': _hex(l6), 'rgb': _rgbstr(accent_a), 'l4rgb': _rgbstr(l4),
        'card': _rgbstr(_hsv(ah, bs, 0.15)), 'card2': _rgbstr(_hsv(ah, bs, 0.23)),
        'side': _rgbstr(_hsv(ah, bs, 0.11)), 'input': _rgbstr(_hsv(ah, bs, 0.13)),
        'text': '#f5f7fb', 'muted': _hex(_hsv(hue, 0.14, 0.82)),
    }


def custom_theme_css(url, pal):
    """body[data-theme="custom"] uchun CSS (faqat tekshirilgan ranglar va storage URL'i)."""
    for key in ('accent_a', 'accent_b', 'l4', 'l6', 'text', 'muted'):
        if not (isinstance(pal.get(key), str) and len(pal[key]) == 7 and pal[key][0] == '#'):
            return ''
    for key in ('rgb', 'l4rgb', 'card', 'card2', 'side', 'input'):
        parts = str(pal.get(key, '')).split(', ')
        if len(parts) != 3 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
            return ''
    return (
        'body[data-theme="custom"] {'
        f' --bg: #05070d; --card: rgba({pal["card"]}, .72); --card-2: rgba({pal["card2"]}, .78);'
        f' --border: rgba({pal["l4rgb"]}, .30); --text: {pal["text"]}; --muted: {pal["muted"]};'
        f' --input-bg: rgba({pal["input"]}, .72); --input-border: rgba({pal["l4rgb"]}, .32);'
        f' --side-bg: rgba({pal["side"]}, .80);'
        f' --lavender-50: rgba({pal["rgb"]}, .12); --lavender-100: rgba({pal["rgb"]}, .32);'
        f' --lavender-400: {pal["l4"]}; --lavender-500: {pal["accent_a"]}; --lavender-600: {pal["l6"]};'
        f' --accent-rgb: {pal["rgb"]}; --accent-a: {pal["accent_a"]}; --accent-b: {pal["accent_b"]};'
        f' --track: rgba({pal["rgb"]}, .28); }}\n'
        'body[data-theme="custom"]::before { background-image: linear-gradient(rgba(4, 8, 16, .14), '
        f'rgba(4, 8, 16, .44)), url("{url}"); }}\n'
        f'.swatch[data-v="custom"] .dot {{ background-image: url("{url}"); }}\n'
    )
