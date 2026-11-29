import datetime
import json
import random
import secrets
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import Lower
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from dreams.i18n import get_prefs, render, tr

from . import logic
from .forms import FLAGS, LanguageForm, NoteForm, StickerForm, TagForm, WordForm
from .models import (STICKER_COLORS, STICKER_FONTS, Language, Note, Notification, Sticker,
                     StudyTime, Tag, TestResult, WordCard)
from .state import ensure_default_tags, get_state, notify, reset_state

PER_PAGE = 30
TEST_COUNTS = (5, 10, 20, 50)


def T(request, text):
    return tr(text, get_prefs(request)['lang'])


def needs_language(view):
    """Kirgan va kamida bitta tili bor foydalanuvchi uchun; faol til `request.learn_active`."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        langs, active = get_state(request)
        if active is None:
            messages.info(request, T(request, "Avval til qo'shing."))
            return redirect('learn_languages')
        request.learn_active = active
        return view(request, *args, **kwargs)
    return login_required(wrapper)


def body(request):
    """JSON yoki oddiy forma ma'lumotlari."""
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body or b'{}')
        except ValueError:
            return {}
    return request.POST


def safe_next(request, default):
    target = request.GET.get('next') or request.POST.get('next') or ''
    return target if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}) else default


# ---------- Bosh sahifa ----------
@login_required
def home(request):
    langs, active = get_state(request)
    hour = timezone.localtime().hour
    greeting = "Xayrli tong" if 5 <= hour < 12 else "Xayrli kun" if 12 <= hour < 18 else "Xayrli kech"
    ctx = {'greeting': greeting, 'has_langs': bool(langs)}
    if active:
        words = WordCard.objects.filter(user=request.user, language=active)
        ctx.update({
            'n_words': words.count(), 'n_learned': words.filter(learned=True).count(),
            'n_notes': Note.objects.filter(user=request.user, language=active).count(),
            'n_stickers': Sticker.objects.filter(user=request.user, language=active).count(),
            'n_tests': TestResult.objects.filter(user=request.user, language=active, finished=True).count(),
        })
    return render(request, 'learn/home.html', ctx)


# ---------- Tillar ----------
@login_required
def languages(request):
    form = LanguageForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        lang = form.save(commit=False)
        lang.user = request.user
        lang.save()
        request.session['learn_lang'] = lang.pk
        reset_state(request)
        notify(request, "Yangi til qo'shildi", '')
        messages.success(request, T(request, "Til qo'shildi."))
        return redirect('learn_language', pk=lang.pk)
    items = (Language.objects.filter(user=request.user)
             .annotate(n_words=Count('words', distinct=True), n_stickers=Count('stickers', distinct=True),
                       n_tests=Count('tests', filter=Q(tests__finished=True), distinct=True)))
    return render(request, 'learn/languages.html', {'form': form, 'items': items, 'flags': FLAGS,
                                                     'open_form': request.method == 'POST'})


@login_required
def language_detail(request, pk):
    lang = get_object_or_404(Language, pk=pk, user=request.user)
    request.session['learn_lang'] = lang.pk
    reset_state(request)
    words = WordCard.objects.filter(user=request.user, language=lang)
    tests = TestResult.objects.filter(user=request.user, language=lang, finished=True)
    totals = tests.aggregate(c=Sum('correct'), t=Sum('total'))
    return render(request, 'learn/language_detail.html', {
        'lang_obj': lang, 'n_words': words.count(), 'n_learned': words.filter(learned=True).count(),
        'n_notes': Note.objects.filter(user=request.user, language=lang).count(),
        'n_stickers': Sticker.objects.filter(user=request.user, language=lang).count(),
        'n_tests': tests.count(), 'accuracy': logic.percent(totals['c'] or 0, totals['t'] or 0),
        'recent_words': words[:6], 'recent_stickers': Sticker.objects.filter(user=request.user, language=lang)[:4],
    })


@login_required
def language_edit(request, pk):
    lang = get_object_or_404(Language, pk=pk, user=request.user)
    form = LanguageForm(request.POST or None, instance=lang, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        reset_state(request)
        messages.success(request, T(request, "Saqlandi."))
        return redirect('learn_language', pk=lang.pk)
    return render(request, 'learn/language_form.html', {'form': form, 'lang_obj': lang, 'flags': FLAGS})


@login_required
@require_POST
def language_delete(request, pk):
    lang = get_object_or_404(Language, pk=pk, user=request.user)
    for st in Sticker.objects.filter(language=lang).exclude(image=''):
        st.image.delete(save=False)
    lang.delete()
    if request.session.get('learn_lang') == pk:
        request.session.pop('learn_lang', None)
    reset_state(request)
    messages.success(request, T(request, "Til o'chirildi."))
    return redirect('learn_languages')


@login_required
def switch_language(request, pk):
    lang = get_object_or_404(Language, pk=pk, user=request.user)
    request.session['learn_lang'] = lang.pk
    return redirect(safe_next(request, 'learn_home'))


# ---------- Ma'lumot qo'shish ----------
@needs_language
def add_info(request):
    ensure_default_tags(request.user)
    form = TagForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        tag = form.save(commit=False)
        tag.user, tag.kind = request.user, 'note'
        tag.save()
        return redirect('learn_add_entry', tag_id=tag.pk)
    return render(request, 'learn/add_info.html', {'tags': Tag.objects.filter(user=request.user), 'form': form})


@needs_language
def add_entry(request, tag_id):
    tag = get_object_or_404(Tag, pk=tag_id, user=request.user)
    lang = request.learn_active
    if tag.kind == 'word':
        rows, bad = [], []
        if request.method == 'POST':
            rows, bad = logic.parse_word_rows(request.POST.getlist('word'), request.POST.getlist('translation'),
                                              request.POST.getlist('note'), request.POST.getlist('example'))
            if not rows:
                messages.error(request, T(request, "Kamida bitta so'z va tarjima yozing."))
            elif bad:
                messages.error(request, T(request, "So'z va tarjimani to'ldiring:") + ' ' + ', '.join(map(str, bad)))
            else:
                WordCard.objects.bulk_create([WordCard(user=request.user, language=lang, **r) for r in rows])
                messages.success(request, T(request, "Saqlandi.") + f' ({len(rows)})')
                return redirect('learn_words')
        return render(request, 'learn/entry_word.html', {'tag': tag, 'rows': rows or [{}], 'bad': bad})
    form = NoteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        note = form.save(commit=False)
        note.user, note.language, note.tag = request.user, lang, tag
        note.save()
        messages.success(request, T(request, "Saqlandi."))
        return redirect('learn_notes')
    return render(request, 'learn/entry_note.html', {'tag': tag, 'form': form})


# ---------- So'zlar ----------
SORTS = {
    'new': ('-created_at', "Yangilari"), 'old': ('created_at', "Eskilari"),
    'az': (Lower('word'), 'A → Z'), 'za': (Lower('word').desc(), 'Z → A'),
    'hard': ('-wrong_count', "Qiyinlari"),
}


@needs_language
def words(request):
    qs = WordCard.objects.filter(user=request.user, language=request.learn_active)
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(word__icontains=q) | Q(translation__icontains=q) | Q(note__icontains=q) | Q(example__icontains=q))
    show = request.GET.get('show', 'all')
    if show == 'learned':
        qs = qs.filter(learned=True)
    elif show == 'new':
        qs = qs.filter(learned=False)
    sort = request.GET.get('sort', 'new')
    sort = sort if sort in SORTS else 'new'
    order = SORTS[sort][0]
    qs = qs.order_by(order, '-id')
    page = Paginator(qs, PER_PAGE).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'learn/words.html', {
        'page': page, 'q': q, 'sort': sort, 'show': show, 'sorts': [(k, v[1]) for k, v in SORTS.items()],
        'qs_params': params.urlencode(), 'total': page.paginator.count,
    })


@needs_language
def word_edit(request, pk):
    word = get_object_or_404(WordCard, pk=pk, user=request.user)
    form = WordForm(request.POST or None, instance=word)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, T(request, "Saqlandi."))
        return redirect('learn_words')
    return render(request, 'learn/word_edit.html', {'form': form, 'word': word})


@login_required
@require_POST
def word_delete(request, pk):
    get_object_or_404(WordCard, pk=pk, user=request.user).delete()
    messages.success(request, T(request, "O'chirildi."))
    return redirect(safe_next(request, 'learn_words'))


@login_required
@require_POST
def word_toggle(request, pk):
    word = get_object_or_404(WordCard, pk=pk, user=request.user)
    word.learned = not word.learned
    word.streak = 0 if not word.learned else word.streak
    word.save(update_fields=['learned', 'streak', 'updated_at'])
    if request.headers.get('X-Requested-With') == 'fetch':
        return JsonResponse({'ok': True, 'learned': word.learned})
    return redirect(safe_next(request, 'learn_words'))


# ---------- Boshqa ma'lumotlar (grammatika, qoidalar...) ----------
@needs_language
def notes(request):
    ensure_default_tags(request.user)
    qs = Note.objects.filter(user=request.user, language=request.learn_active).select_related('tag')
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(text__icontains=q))
    tag = request.GET.get('tag')
    if tag and tag.isdigit():
        qs = qs.filter(tag_id=int(tag))
    return render(request, 'learn/notes.html', {
        'notes': qs, 'q': q, 'tag': tag or '',
        'tags': Tag.objects.filter(user=request.user, kind='note'),
    })


@needs_language
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    form = NoteForm(request.POST or None, instance=note)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, T(request, "Saqlandi."))
        return redirect('learn_notes')
    return render(request, 'learn/entry_note.html', {'tag': note.tag, 'form': form, 'editing': True, 'note': note})


@login_required
@require_POST
def note_delete(request, pk):
    get_object_or_404(Note, pk=pk, user=request.user).delete()
    messages.success(request, T(request, "O'chirildi."))
    return redirect('learn_notes')


# ---------- Test ----------
@needs_language
def test_home(request):
    lang = request.learn_active
    qs = WordCard.objects.filter(user=request.user, language=lang)
    translations = list(qs.values_list('translation', flat=True))
    history = TestResult.objects.filter(user=request.user, language=lang, finished=True)[:8]
    return render(request, 'learn/test.html', {
        'n_words': len(translations), 'n_unlearned': qs.filter(learned=False).count(),
        'can_choice': logic.distinct_count(translations) >= 4, 'history': history, 'counts': TEST_COUNTS,
    })


@login_required
@require_POST
def test_start(request):
    langs, active = get_state(request)
    if active is None:
        return JsonResponse({'ok': False, 'error': T(request, "Avval til qo'shing.")}, status=400)
    data = body(request)
    mode = data.get('mode')
    scope = data.get('scope', 'all')
    try:
        count = int(data.get('count', 10))
    except (TypeError, ValueError):
        count = 10
    count = max(1, min(count, 50))
    if mode not in ('choice', 'written'):
        return JsonResponse({'ok': False, 'error': 'mode'}, status=400)
    base = WordCard.objects.filter(user=request.user, language=active)
    pool = list(base.filter(learned=False) if scope == 'new' else base)
    if not pool:
        return JsonResponse({'ok': False, 'error': T(request, "Test uchun so'z yetarli emas.")}, status=400)
    all_translations = list(base.values_list('translation', flat=True))
    if mode == 'choice' and logic.distinct_count(all_translations) < 4:
        return JsonResponse({'ok': False, 'error': T(request, "Variantli test uchun kamida 4 ta turli so'z kerak.")}, status=400)
    sample = random.sample(pool, min(count, len(pool)))
    details, questions = [], []
    for i, w in enumerate(sample):
        item = {'id': w.pk, 'word': w.word, 'right': w.translation, 'answer': None, 'ok': None}
        q = {'i': i, 'word': w.word}
        if mode == 'choice':
            options = logic.build_options(w.translation, all_translations)
            item['options'] = options
            q['options'] = options
        details.append(item)
        questions.append(q)
    test = TestResult.objects.create(user=request.user, language=active, mode=mode, total=len(sample), details=details)
    return JsonResponse({'ok': True, 'test_id': test.pk, 'mode': mode, 'total': test.total, 'questions': questions})


@login_required
@require_POST
def test_answer(request, pk):
    data = body(request)
    try:
        i = int(data.get('i'))
    except (TypeError, ValueError):
        return JsonResponse({'ok': False}, status=400)
    answer = str(data.get('answer', ''))[:300]
    with transaction.atomic():
        test = get_object_or_404(TestResult.objects.select_for_update(), pk=pk, user=request.user, finished=False)
        if not 0 <= i < len(test.details):
            return JsonResponse({'ok': False}, status=400)
        item = test.details[i]
        if item['ok'] is None:
            if test.mode == 'choice':
                ok = logic.normalize(answer) == logic.normalize(item['right'])
            else:
                ok = logic.is_correct(answer, item['right'])
            item['answer'], item['ok'] = answer, ok
            test.answered += 1
            test.correct += int(ok)
            test.save(update_fields=['details', 'answered', 'correct'])
            word = WordCard.objects.filter(pk=item['id'], user=request.user).first()
            if word:
                if ok:
                    word.correct_count += 1
                    word.streak += 1
                    if word.streak >= 3:
                        word.learned = True
                else:
                    word.wrong_count += 1
                    word.streak = 0
                word.save(update_fields=['correct_count', 'wrong_count', 'streak', 'learned', 'updated_at'])
    return JsonResponse({'ok': True, 'correct': item['ok'], 'right': item['right'],
                         'answered': test.answered, 'score': test.correct})


@login_required
@require_POST
def test_finish(request, pk):
    test = get_object_or_404(TestResult, pk=pk, user=request.user)
    if not test.finished:
        if test.answered == 0:
            test.delete()
            return JsonResponse({'ok': True, 'empty': True, 'url': ''})
        now = timezone.now()
        test.finished, test.finished_at = True, now
        test.seconds = min(int((now - test.created_at).total_seconds()), 7200)
        test.save(update_fields=['finished', 'finished_at', 'seconds'])
        percent = logic.percent(test.correct, test.total)
        Notification.objects.create(
            user=request.user, url=reverse('learn_test_result', args=[test.pk]),
            text=f"{T(request, 'Test yakunlandi')}: {test.correct}/{test.total} ({percent}%)")
        learned = WordCard.objects.filter(user=request.user, learned=True).count()
        if learned and learned % 10 == 0:
            notify(request, "Yangi bosqich: yodlangan so'zlar", '')
    return JsonResponse({'ok': True, 'url': reverse('learn_test_result', args=[test.pk])})


@login_required
def test_result(request, pk):
    test = get_object_or_404(TestResult, pk=pk, user=request.user, finished=True)
    return render(request, 'learn/test_result.html', {
        'test': test, 'percent': logic.percent(test.correct, test.total),
        'skipped': test.total - test.answered, 'wrong_answers': test.answered - test.correct,
        'minutes': test.seconds // 60, 'secs': test.seconds % 60,
    })


# ---------- Stickerlar ----------
@needs_language
def stickers(request):
    items = Sticker.objects.filter(user=request.user, language=request.learn_active)
    return render(request, 'learn/stickers.html', {'items': items})


def sticker_context(form, sticker=None):
    return {'form': form, 'sticker': sticker, 'colors': STICKER_COLORS, 'fonts': STICKER_FONTS}


@needs_language
def sticker_create(request):
    initial = {'color': 'yellow', 'font': 'hand', 'text_color': '#2b2140', 'font_size': 22, 'text_x': 50, 'text_y': 50}
    form = StickerForm(request.POST or None, request.FILES or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        st = form.save(commit=False)
        st.user, st.language = request.user, request.learn_active
        st.tilt = random.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        st.save()
        messages.success(request, T(request, "Sticker saqlandi."))
        return redirect('learn_stickers')
    return render(request, 'learn/sticker_form.html', sticker_context(form))


@needs_language
def sticker_edit(request, pk):
    sticker = get_object_or_404(Sticker, pk=pk, user=request.user)
    old_image = sticker.image.name if sticker.image else ''
    form = StickerForm(request.POST or None, request.FILES or None, instance=sticker)
    if request.method == 'POST' and form.is_valid():
        st = form.save(commit=False)
        uploaded = 'image' in request.FILES
        removed = form.cleaned_data.get('remove_image') and not uploaded
        if removed:
            st.image = ''
        if old_image and (uploaded or removed):
            sticker.image.storage.delete(old_image)  # eski rasm bazadan o'chiriladi
        st.save()
        messages.success(request, T(request, "Sticker saqlandi."))
        return redirect('learn_stickers')
    return render(request, 'learn/sticker_form.html', sticker_context(form, sticker))


@login_required
@require_POST
def sticker_delete(request, pk):
    sticker = get_object_or_404(Sticker, pk=pk, user=request.user)
    if sticker.image:
        sticker.image.delete(save=False)
    sticker.delete()
    messages.success(request, T(request, "O'chirildi."))
    return redirect('learn_stickers')


# ---------- Statistika ----------
@login_required
def stats(request):
    user = request.user
    words = WordCard.objects.filter(user=user)
    tests = TestResult.objects.filter(user=user, finished=True)
    totals = tests.aggregate(c=Sum('correct'), t=Sum('total'))
    seconds = StudyTime.objects.filter(user=user).aggregate(s=Sum('seconds'))['s'] or 0
    hours, minutes = logic.split_duration(seconds)

    last_tests = list(tests.order_by('-created_at')[:10])[::-1]
    accuracy = [{'label': t.created_at.strftime('%d.%m'), 'value': logic.percent(t.correct, t.total)} for t in last_tests]

    today = timezone.localdate()
    days = [today - datetime.timedelta(days=i) for i in range(13, -1, -1)]
    by_day = {r['date']: r['s'] for r in StudyTime.objects.filter(user=user, date__gte=days[0])
              .values('date').annotate(s=Sum('seconds'))}
    study = [{'label': d.strftime('%d.%m'), 'value': round(by_day.get(d, 0) / 60)} for d in days]

    per_lang = list(Language.objects.filter(user=user).annotate(
        n=Count('words', distinct=True), learned=Count('words', filter=Q(words__learned=True), distinct=True)))
    langs_chart = [{'label': f'{l.flag} {l.name}', 'value': l.n, 'extra': l.learned} for l in per_lang]
    ctx = {
        'n_langs': len(per_lang), 'n_learned': words.filter(learned=True).count(), 'n_cards': words.count(),
        'n_stickers': Sticker.objects.filter(user=user).count(), 'n_tests': tests.count(),
        'n_correct': totals['c'] or 0, 'n_answers': totals['t'] or 0,
        'accuracy_total': logic.percent(totals['c'] or 0, totals['t'] or 0),
        'hours': hours, 'minutes': minutes, 'per_lang': per_lang,
        'chart_data': {'accuracy': accuracy, 'study': study, 'languages': langs_chart},
    }
    return render(request, 'learn/stats.html', ctx)


@login_required
@require_POST
def heartbeat(request):
    """Sahifada faol bo'lish vaqtini hisoblaydi (har 15 soniyada, ko'rinib turgan sahifadan)."""
    last = request.session.get('learn_beat', 0)
    now = timezone.now().timestamp()
    if now - last < 10:
        return JsonResponse({'ok': True, 'skipped': True})
    request.session['learn_beat'] = now
    langs, active = get_state(request)
    row, _ = StudyTime.objects.get_or_create(user=request.user, language=active, date=timezone.localdate())
    StudyTime.objects.filter(pk=row.pk).update(seconds=F('seconds') + 15)
    return JsonResponse({'ok': True})


@login_required
@require_POST
def notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'ok': True})
