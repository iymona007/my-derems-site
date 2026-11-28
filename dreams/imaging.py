"""Rasmlarni saqlashdan oldin kichraytirish (Django'siz, sof Pillow)."""
import io

MAX_SIDE = 1600           # eng uzun tomon, piksel
THRESHOLD = 700 * 1024    # shundan kichik rasmlarga tegilmaydi


def shrink_image_bytes(data, name=''):
    """Katta rasmni (telefon suratlarini) 1600 px gacha kichraytiradi, formatini saqlaydi.

    Xato bo'lsa yoki foyda bo'lmasa asl baytlarni qaytaradi. GIF (animatsiya) ga tegilmaydi.
    """
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    if len(data) <= THRESHOLD or ext in ('gif', 'svg'):
        return data
    try:
        from PIL import Image, ImageOps
        img = Image.open(io.BytesIO(data))
        fmt = (img.format or '').upper()
        if fmt not in ('JPEG', 'PNG', 'WEBP'):
            return data
        img = ImageOps.exif_transpose(img)  # telefon rasmlari aylanib qolmasin
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        if fmt == 'JPEG':
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            img.save(out, 'JPEG', quality=85, optimize=True, progressive=True)
        elif fmt == 'PNG':
            img.save(out, 'PNG', optimize=True)
        else:
            img.save(out, 'WEBP', quality=85)
        result = out.getvalue()
        return result if len(result) < len(data) else data
    except Exception:
        return data
