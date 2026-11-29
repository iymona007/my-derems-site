"""Til o'rganish bo'limining sof mantiqi (Django'siz — alohida sinab ko'riladi)."""
import random
import re
import unicodedata

APOSTROPHES = ('ʻ', 'ʼ', '‘', '’', '`', '´')
SPLIT_RE = re.compile(r'[;,/|]')


def normalize(text):
    """Katta-kichik harf, ortiqcha bo'sh joy va tinish belgilari hisobga olinmaydi."""
    s = unicodedata.normalize('NFKC', text or '').casefold()
    for a in APOSTROPHES:
        s = s.replace(a, "'")
    s = re.sub(r'\s+', ' ', s).strip()
    return s.strip(" .,!?;:…\"'()[]")


def variants(translation):
    """'olma, olmaxon' kabi bir nechta tarjimadan har biri to'g'ri javob hisoblanadi."""
    out = {normalize(p) for p in SPLIT_RE.split(translation or '')}
    out.add(normalize(translation))
    out.discard('')
    return out


def is_correct(answer, translation):
    na = normalize(answer)
    return bool(na) and na in variants(translation)


def build_options(correct, others, k=3, rng=random):
    """To'g'ri javob + k ta boshqa (takrorlanmaydigan) variant, aralashtirilgan."""
    seen = {normalize(correct)}
    pool = []
    for o in others:
        n = normalize(o)
        if n and n not in seen:
            seen.add(n)
            pool.append(o)
    rng.shuffle(pool)
    options = [correct] + pool[:k]
    rng.shuffle(options)
    return options


def distinct_count(translations):
    return len({normalize(t) for t in translations if normalize(t)})


def percent(part, total):
    return round(part * 100 / total) if total else 0


def split_duration(seconds):
    """(soat, daqiqa) — shablonda so'zlar bilan yoziladi."""
    seconds = max(0, int(seconds or 0))
    return seconds // 3600, (seconds % 3600) // 60


def parse_word_rows(words, translations, notes, examples, limit=50):
    """Forma qatorlaridan so'zlarni oladi. Qaytaradi: (qatorlar, xato_qator_raqamlari)."""
    rows, bad = [], []
    for i, (w, t, n, e) in enumerate(zip(words, translations, notes, examples), 1):
        w, t, n, e = (w or '').strip()[:200], (t or '').strip()[:300], (n or '').strip()[:1000], (e or '').strip()[:1000]
        if not (w or t or n or e):
            continue
        if not (w and t):
            bad.append(i)
        rows.append({'word': w, 'translation': t, 'note': n, 'example': e})
        if len(rows) >= limit:
            break
    return rows, bad
