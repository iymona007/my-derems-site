import datetime
import io
import logging
import secrets

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404, JsonResponse
from django.core.files.base import ContentFile
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from universe.services import XP_ACHIEVED, XP_NEW_DREAM, award, today_mission

from .choices import CATEGORIES, MOODS, STAGES
from .dua_seed import ensure_presets
from .duas import CATEGORIES, CATEGORY_MAP, DUAS
from .forms import GoalForm, DreamForm, DuaForm, GratitudeForm, PastForm, ProfileForm, SettingsForm, UploadForm
from PIL import Image

from .i18n import VALID_LANGS, VALID_THEMES, get_prefs, render, tr
from .advice import ADVICE, ADVICE_DUA, ADVICE_INTRO
from .palette import custom_theme_css, extract_palette
from .models import GoalStep, Goal, Comment, Dream, DreamImage, Dua, DuaFavorite, Gratitude, GratitudeImage, Habit, HabitLog, PastEntry, PastImage, Photo, Profile
from .quotes import QUOTES

logger = logging.getLogger(__name__)

PER_PAGE = 9
MAX_HABITS = 30

BISMILLAH_AR = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
BISMILLAH_READING = "Bismillahir rohmanir rohiym."
BISMILLAH_MEANING = "Mehribon va rahmli Alloh nomi bilan."


def T(request, text):
    """View ichidagi xabarlarni tanlangan tilga o'giradi."""
    return tr(text, get_prefs(request)['lang'])


def dream_queryset():
    return (
        Dream.objects.select_related('user', 'user__profile')
        .prefetch_related('images')
        .annotate(
            like_count=Count('likes', distinct=True),
            comment_count=Count('comments', distinct=True),
        )
        .order_by('-created_at', '-id')
    )


def paginate(request, queryset, per_page=PER_PAGE):
    page = Paginator(queryset, per_page).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return page, params.urlencode()


def can_view(request, dream):
    return dream.visibility == 'public' or dream.user_id == request.user.id


def save_images(dream, files):
    for f in files:
        DreamImage.objects.create(dream=dream, image=f)


def int_list(values):
    return [int(v) for v in values if str(v).isdigit()]


def habit_rows_for(request, dream):
    """Forma uchun odat qatorlari: POST bo'lsa kiritilganlari, aks holda bazadagilari."""
    if request.method == 'POST':
        ids = request.POST.getlist('habit_id')
        titles = request.POST.getlist('habit_title')
        rows = [{'id': i, 'title': t} for i, t in zip(ids, titles)]
    elif dream is not None:
        rows = [{'id': h.pk, 'title': h.title} for h in dream.habits.all()]
    else:
        rows = []
    return rows or [{'id': '', 'title': ''}]


def save_habits(dream, post):
    """Formadagi odatlarni saqlaydi: yangi qo'shadi, o'zgarganini yangilaydi, olib tashlanganini o'chiradi."""
    rows = []
    for hid, title in zip(post.getlist('habit_id'), post.getlist('habit_title')):
        title = ' '.join(title.split())[:120]
        if title:
            rows.append((hid.strip(), title))
    existing = {str(h.pk): h for h in dream.habits.all()}
    keep = set()
    for pos, (hid, title) in enumerate(rows[:MAX_HABITS]):
        habit = existing.get(hid)
        if habit:
            keep.add(str(habit.pk))
            if habit.title != title or habit.position != pos:
                habit.title, habit.position = title, pos
                habit.save(update_fields=['title', 'position'])
        else:
            Habit.objects.create(dream=dream, title=title, position=pos)
    for pk, habit in existing.items():
        if pk not in keep:
            habit.delete()


def dua_text(request, arabic, reading, meaning):
    parts = []
    if arabic:
        parts.append(arabic)
    if reading:
        parts.append(T(request, "O'qilishi:") + ' ' + reading)
    if meaning:
        parts.append((T(request, "Ma'nosi:") + ' ' if reading else '') + meaning)
    return '\n'.join(parts)


def picker_duas(request):
    """Orzu formasidagi "Duolar" tugmasi uchun barcha duolar."""
    items = [{
        'title': T(request, 'Bismillah'),
        'arabic': BISMILLAH_AR,
        'text': dua_text(request, BISMILLAH_AR, BISMILLAH_READING, T(request, BISMILLAH_MEANING)),
    }]
    for d in DUAS:
        items.append({
            'title': T(request, d['title']),
            'arabic': d.get('arabic', ''),
            'text': dua_text(request, d.get('arabic', ''), T(request, d.get('reading', '')) if d.get('reading') else '',
                             T(request, d.get('meaning', ''))),
        })
    for d in visible_duas(request).filter(user__isnull=False)[:200]:
        items.append({
            'title': d.title or T(request, 'Duo'),
            'arabic': d.arabic,
            'text': dua_text(request, d.arabic, d.reading, d.meaning),
        })
    return items


def custom_chips():
    seen = {}
    names = (Dream.objects.filter(visibility='public').exclude(custom_category='')
             .values_list('custom_category', flat=True).distinct())
    for name in names:
        seen.setdefault(name.lower(), name)
    return sorted(seen.values(), key=str.lower)[:30]


def home_extras():
    """Bosh sahifadagi qiziqarli bloklar."""
    day = timezone.localdate().toordinal()
    public = Dream.objects.filter(visibility='public')
    quran_duas = [d for d in DUAS if d.get('arabic')]
    return {
        'show_extras': True,
        'quote': QUOTES[day % len(QUOTES)],
        'dua_of_day': quran_duas[day % len(quran_duas)],
        'stat_dreams': public.count(),
        'stat_achieved': public.filter(stage='achieved').count(),
        'stat_users': get_user_model().objects.count(),
        'stat_images': DreamImage.objects.filter(dream__visibility='public').count(),
        'door': today_mission(),
        'popular': dream_queryset().filter(visibility='public', like_count__gt=0).order_by('-like_count', '-created_at')[:3],
        'achieved_dreams': dream_queryset().filter(visibility='public', stage='achieved')[:3],
    }


# ---------- Lenta ----------

def feed(request):
    qs = dream_queryset().filter(visibility='public')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(description__icontains=q) | Q(user__username__icontains=q)
            | Q(custom_category__icontains=q)
        )

    custom = ' '.join(request.GET.get('custom', '').split())[:40]
    if custom:
        qs = qs.filter(custom_category__iexact=custom)

    selected = {}
    for field, choices in (('category', CATEGORIES), ('stage', STAGES), ('mood', MOODS)):
        value = request.GET.get(field, '')
        if value in {item[0] for item in choices}:
            qs = qs.filter(**{field: value})
        else:
            value = ''
        selected[field] = value

    dreams, qs_str = paginate(request, qs)
    filtered = bool(q or custom or selected['category'] or selected['stage'] or selected['mood'])
    extra = home_extras() if (not filtered and dreams.number == 1) else {}
    return render(request, 'dreams/feed.html', {
        **extra,
        'dreams': dreams,
        'qs_str': qs_str,
        'q': q,
        'custom': custom,
        'filtered': filtered,
        'categories': CATEGORIES,
        'stages': STAGES,
        'moods': MOODS,
        'custom_chips': custom_chips(),
        'categories': [(item[0], item[1] + " " + item[2]) for item in CATEGORIES],
        'stages': STAGES,
        'moods': MOODS,
    })


# ---------- Orzu ----------

def dream_detail(request, pk):
    dream = get_object_or_404(dream_queryset(), pk=pk)
    if not can_view(request, dream):
        raise Http404
    liked = request.user.is_authenticated and dream.likes.filter(pk=request.user.pk).exists()
    comments = dream.comments.select_related('user', 'user__profile')
    return render(request, 'dreams/dream_detail.html', {
        'dream': dream,
        'liked': liked,
        'comments': comments,
    })


@login_required
def dream_create(request):
    prefs, _ = Profile.objects.get_or_create(user=request.user)
    initial = {
        'dream_date': timezone.localdate(),
        'visibility': prefs.default_visibility,
        'bismillah': prefs.default_bismillah,
    }
    form = DreamForm(request.POST or None, request.FILES or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        dream = form.save(commit=False)
        dream.user = request.user
        gained = XP_NEW_DREAM
        if dream.stage == 'achieved':
            dream.achieved_awarded = True
            gained += XP_ACHIEVED
        dream.save()
        save_images(dream, form.cleaned_data['images'])
        save_habits(dream, request.POST)
        award(request.user, gained)
        messages.success(request, T(request, "Orzu joylandi!") + f" +{gained} XP ✨")
        return redirect('dream_detail', pk=dream.pk)
    return render(request, 'dreams/dream_form.html', {
        'form': form, 'dream': None, 'duas_data': picker_duas(request), **advice_context(),
        'habit_rows': habit_rows_for(request, None),
    })


@login_required
def dream_edit(request, pk):
    dream = get_object_or_404(Dream, pk=pk, user=request.user)
    delete_ids = int_list(request.POST.getlist('delete_images')) if request.method == 'POST' else []
    existing = dream.images.count() - dream.images.filter(pk__in=delete_ids).count()

    form = DreamForm(request.POST or None, request.FILES or None, instance=dream, existing_count=existing)
    if request.method == 'POST' and form.is_valid():
        dream = form.save(commit=False)
        gained = 0
        if dream.stage == 'achieved' and not dream.achieved_awarded:
            dream.achieved_awarded = True
            gained = XP_ACHIEVED
        dream.save()

        for img in dream.images.filter(pk__in=delete_ids):
            img.image.delete(save=False)
            img.delete()
        save_images(dream, form.cleaned_data['images'])
        save_habits(dream, request.POST)

        if gained:
            award(request.user, gained)
            messages.success(request, T(request, "Tabriklaymiz, orzu amalga oshdi!") + f" +{gained} XP 🏆")
        else:
            messages.success(request, T(request, "O'zgarishlar saqlandi."))
        return redirect('dream_detail', pk=dream.pk)
    return render(request, 'dreams/dream_form.html', {
        'form': form, 'dream': dream, 'duas_data': picker_duas(request), **advice_context(),
        'habit_rows': habit_rows_for(request, dream),
    })


@login_required
def dream_delete(request, pk):
    dream = get_object_or_404(Dream, pk=pk, user=request.user)
    if request.method == 'POST':
        for img in dream.images.all():
            img.image.delete(save=False)
        dream.delete()
        messages.success(request, T(request, "Orzu o'chirildi."))
        return redirect('profile', username=request.user.username)
    return render(request, 'dreams/dream_confirm_delete.html', {'dream': dream})


@login_required
@require_POST
def dream_like(request, pk):
    dream = get_object_or_404(Dream, pk=pk)
    if not can_view(request, dream):
        raise Http404
    if dream.likes.filter(pk=request.user.pk).exists():
        dream.likes.remove(request.user)
    else:
        dream.likes.add(request.user)
    return redirect('dream_detail', pk=dream.pk)


@login_required
@require_POST
def comment_add(request, pk):
    dream = get_object_or_404(Dream, pk=pk)
    if not can_view(request, dream):
        raise Http404
    text = request.POST.get('text', '').strip()
    if not text:
        messages.error(request, T(request, "Izoh bo'sh bo'lmasligi kerak."))
    elif len(text) > 1000:
        messages.error(request, T(request, "Izoh 1000 belgidan oshmasligi kerak."))
    else:
        Comment.objects.create(dream=dream, user=request.user, text=text)
        messages.success(request, T(request, "Izoh qo'shildi."))
    return redirect(f"{dream.get_absolute_url()}#comments")


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment.objects.select_related('dream'), pk=pk)
    if request.user.id not in (comment.user_id, comment.dream.user_id):
        raise Http404
    dream = comment.dream
    comment.delete()
    messages.success(request, T(request, "Izoh o'chirildi."))
    return redirect(f"{dream.get_absolute_url()}#comments")


# ---------- Duolar ----------

def advice_context():
    return {'advice': ADVICE, 'advice_intro': ADVICE_INTRO, 'advice_dua': ADVICE_DUA}


def advice_page(request):
    return render(request, 'dreams/advice.html', advice_context())


APOSTROPHES = ("'", '‘', '’', 'ʻ', '`')


def visible_duas(request):
    """Tayyor duolar + hammaga ochiq duolar + foydalanuvchining o'zinikilari."""
    ensure_presets()
    cond = Q(user__isnull=True) | Q(is_public=True)
    if request.user.is_authenticated:
        cond |= Q(user=request.user)
    return Dua.objects.filter(cond).select_related('user')


def _text_search(qs, query, fields):
    """Har bir so'z (apostrof turlariga qaramay) ko'rsatilgan maydonlardan birida topilishi kerak."""
    for word in query.split()[:6]:
        variants = {word}
        if any(a in word for a in APOSTROPHES):
            for a in APOSTROPHES:
                variants.add(''.join(a if c in APOSTROPHES else c for c in word))
        cond = Q()
        for v in variants:
            for f in fields:
                cond |= Q(**{f + '__icontains': v})
        qs = qs.filter(cond)
    return qs


def search_duas(qs, query):
    """Har bir so'z (apostrof turlariga qaramay) nom, maqsad, matn, talaffuz, ma'no yoki manbadan topilishi kerak."""
    for word in query.split()[:6]:
        variants = {word}
        if any(a in word for a in APOSTROPHES):
            for a in APOSTROPHES:
                variants.add(''.join(a if c in APOSTROPHES else c for c in word))
        cond = Q()
        for v in variants:
            for f in ('title', 'purpose', 'arabic', 'reading', 'meaning', 'source'):
                cond |= Q(**{f + '__icontains': v})
        qs = qs.filter(cond)
    return qs


def sort_duas(items):
    """Tayyor duolar avval (qo'shilgan tartibida), keyin foydalanuvchilarniki (yangisi birinchi)."""
    return sorted(items, key=lambda d: (d.user_id is not None, d.pk if d.user_id is None else -d.pk))


def fav_ids_for(request):
    if not request.user.is_authenticated:
        return set()
    return set(DuaFavorite.objects.filter(user=request.user).values_list('dua_id', flat=True))


def dua_base_context(request, counts=None):
    fav = fav_ids_for(request)
    cats = [dict(CATEGORY_MAP[slug], count=(counts or {}).get(slug, 0)) for slug, *_ in CATEGORIES]
    return {'categories': cats, 'fav_ids': fav, 'fav_total': len(fav)}


def category_counts(qs):
    return {r['category']: r['n'] for r in qs.order_by().values('category').annotate(n=Count('id'))}


def duolar(request):
    qs = visible_duas(request)
    ctx = dua_base_context(request, category_counts(qs))
    q = (request.GET.get('q') or '').strip()
    ctx.update({'q': q, 'form': DuaForm(initial={'category': 'orzu'}), 'total': qs.count()})
    if q:
        ctx['results'] = sort_duas(search_duas(qs, q))
    return render(request, 'dreams/duolar.html', ctx)


def dua_category(request, cat):
    if cat not in CATEGORY_MAP:
        raise Http404
    qs = visible_duas(request)
    ctx = dua_base_context(request, category_counts(qs))
    q = (request.GET.get('q') or '').strip()
    items = qs.filter(category=cat)
    if q:
        items = search_duas(items, q)
    ctx.update({'cat': CATEGORY_MAP[cat], 'items': sort_duas(items), 'q': q,
                'form': DuaForm(initial={'category': cat})})
    return render(request, 'dreams/dua_category.html', ctx)


@login_required
def dua_favorites(request):
    order = list(DuaFavorite.objects.filter(user=request.user).values_list('dua_id', flat=True))
    q = (request.GET.get('q') or '').strip()
    qs = visible_duas(request).filter(id__in=order)
    if q:
        qs = search_duas(qs, q)
    by_id = {d.pk: d for d in qs}
    ctx = dua_base_context(request)
    ctx.update({'items': [by_id[i] for i in order if i in by_id], 'q': q})
    return render(request, 'dreams/dua_favorites.html', ctx)


def _dua_form_page(request, form, dua=None):
    ctx = dua_base_context(request)
    ctx.update({'form': form, 'dua': dua})
    return render(request, 'dreams/dua_form.html', ctx)


@login_required
def dua_add(request):
    ensure_presets()
    cat = request.GET.get('cat')
    form = DuaForm(request.POST or None, initial={'category': cat if cat in CATEGORY_MAP else 'orzu'})
    if request.method == 'POST' and form.is_valid():
        dua = form.save(commit=False)
        dua.user = request.user
        dua.save()
        messages.success(request, T(request, "Duo qo'shildi. Rahmat! 🤲"))
        return redirect(f"{reverse('dua_category', args=[dua.category])}#dua-{dua.pk}")
    return _dua_form_page(request, form)


@login_required
def dua_edit(request, pk):
    dua = get_object_or_404(Dua, pk=pk, user=request.user)
    form = DuaForm(request.POST or None, instance=dua)
    if request.method == 'POST' and form.is_valid():
        dua = form.save()
        messages.success(request, T(request, "Saqlandi."))
        return redirect(f"{reverse('dua_category', args=[dua.category])}#dua-{dua.pk}")
    return _dua_form_page(request, form, dua)


@login_required
@require_POST
def dua_delete(request, pk):
    dua = get_object_or_404(Dua, pk=pk, user__isnull=False)
    if request.user.id != dua.user_id and not request.user.is_staff:
        raise Http404
    category = dua.category
    dua.delete()
    messages.success(request, T(request, "Duo o'chirildi."))
    target = request.POST.get('next') or ''
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return redirect(target)
    return redirect('dua_category', cat=category)


@login_required
@require_POST
def dua_favorite(request, pk):
    dua = get_object_or_404(visible_duas(request), pk=pk)
    fav, created = DuaFavorite.objects.get_or_create(user=request.user, dua=dua)
    if not created:
        fav.delete()
    if request.headers.get('X-Requested-With') == 'fetch':
        return JsonResponse({'ok': True, 'favorite': created,
                             'total': DuaFavorite.objects.filter(user=request.user).count()})
    target = request.POST.get('next') or ''
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return redirect(target)
    return redirect('duolar')


# ---------- O'tmish ----------

@login_required
def past_list(request):
    qs = PastEntry.objects.filter(user=request.user).prefetch_related('images')
    entries, qs_str = paginate(request, qs, per_page=10)
    return render(request, 'dreams/past_list.html', {'entries': entries, 'qs_str': qs_str})


@login_required
def past_add(request):
    today = timezone.localdate()
    form = PastForm(request.POST or None, request.FILES or None,
                    initial={'kind': 'date', 'date': today, 'year': today.year - 1})
    if request.method == 'POST' and form.is_valid():
        cd = form.cleaned_data
        try:
            with transaction.atomic():
                entry = PastEntry(user=request.user, kind=cd['kind'], title=cd['title'], text=cd['text'])
                if cd['kind'] == 'year':
                    entry.year = cd['year']
                else:
                    entry.date = cd['date']
                entry.save()
                for f in cd['images']:
                    PastImage.objects.create(entry=entry, image=f)
        except Exception:  # rasm yoki bazaga yozishda xato bo'lsa, formada qolamiz
            logger.exception('Xotirani saqlashda xato')
            messages.error(request, T(request, "Xotira saqlanmadi. Qayta urinib ko'ring."))
            return render(request, 'dreams/past_form.html', {'form': form})
        messages.success(request, T(request, "Xotira saqlandi."))
        return redirect('past_list')
    return render(request, 'dreams/past_form.html', {'form': form})


@login_required
@require_POST
def past_delete(request, pk):
    entry = get_object_or_404(PastEntry, pk=pk, user=request.user)
    for img in entry.images.all():
        img.image.delete(save=False)
    entry.delete()
    messages.success(request, T(request, "Xotira o'chirildi."))
    return redirect('past_list')


# ---------- Albom ----------

def render_album(request, form):
    photos, qs_str = paginate(request, Photo.objects.filter(user=request.user), per_page=24)
    return render(request, 'dreams/album.html', {
        'photos': photos, 'qs_str': qs_str, 'form': form, 'today': timezone.localdate(),
    })


@login_required
def album(request):
    return render_album(request, UploadForm(initial={'date': timezone.localdate()}))


@login_required
@require_POST
def album_upload(request):
    form = UploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return render_album(request, form)
    cd = form.cleaned_data
    common_date = cd['date'] or timezone.localdate()
    captions = request.POST.getlist('captions')
    dates = request.POST.getlist('dates')
    for i, f in enumerate(cd['images']):
        caption = (captions[i].strip() if i < len(captions) else '') or cd['caption']
        try:
            own_date = parse_date(dates[i]) if i < len(dates) and dates[i] else None
        except ValueError:
            own_date = None
        Photo.objects.create(user=request.user, image=f, caption=caption[:200], date=own_date or common_date)
    messages.success(request, T(request, "Rasmlar albomga qo'shildi."))
    return redirect('album')


@login_required
@require_POST
def photo_edit(request, pk):
    photo = get_object_or_404(Photo, pk=pk, user=request.user)
    photo.caption = request.POST.get('caption', '').strip()[:200]
    try:
        d = parse_date(request.POST.get('date', ''))
    except ValueError:
        d = None
    if d:
        photo.date = d
    photo.save()
    messages.success(request, T(request, "O'zgarishlar saqlandi."))
    return redirect(request.POST.get('next') if url_has_allowed_host_and_scheme(
        request.POST.get('next'), allowed_hosts={request.get_host()}) else 'album')


@login_required
@require_POST
def photo_delete(request, pk):
    photo = get_object_or_404(Photo, pk=pk, user=request.user)
    photo.image.delete(save=False)
    photo.delete()
    messages.success(request, T(request, "Rasm o'chirildi."))
    return redirect('album')


# ---------- Profil va sozlamalar ----------

def profile(request, username):
    profile_user = get_object_or_404(get_user_model(), username=username)
    Profile.objects.get_or_create(user=profile_user)

    qs = dream_queryset().filter(user=profile_user)
    if request.user != profile_user:
        qs = qs.filter(visibility='public')

    total = qs.count()
    achieved = qs.filter(stage='achieved').count()
    dreams, qs_str = paginate(request, qs)
    return render(request, 'profile.html', {
        'profile_user': profile_user,
        'dreams': dreams,
        'qs_str': qs_str,
        'total': total,
        'achieved': achieved,
    })


@login_required
def profile_edit(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile_obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, T(request, "Profil yangilandi."))
        return redirect('profile', username=request.user.username)
    return render(request, 'dreams/profile_edit.html', {'form': form})


def set_lang_cookie(response, lang):
    response.set_cookie('lang', lang, max_age=60 * 60 * 24 * 365, samesite='Lax')
    return response


def set_theme_cookie(response, theme):
    response.set_cookie('theme', theme, max_age=60 * 60 * 24 * 365, samesite='Lax')
    return response


@login_required
def settings_page(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    form = SettingsForm(request.POST or None, instance=profile_obj)
    if request.method == 'POST' and form.is_valid():
        saved = form.save()
        request._site_prefs = {'lang': saved.language, 'theme': saved.theme}
        messages.success(request, T(request, "Sozlamalar saqlandi."))
        response = redirect('settings')
        set_theme_cookie(response, saved.theme)
        return set_lang_cookie(response, saved.language)
    return render(request, 'dreams/settings.html', {'form': form})


def set_language(request, code):
    if code not in VALID_LANGS:
        raise Http404
    if request.user.is_authenticated:
        Profile.objects.update_or_create(user=request.user, defaults={'language': code})
    target = request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        target = '/'
    return set_lang_cookie(redirect(target), code)


@require_POST
def set_theme(request, code):
    """Rang tanlanganda darhol saqlaydi (sozlamalar sahifasidagi rang doiralari)."""
    if code not in VALID_THEMES:
        raise Http404
    if request.user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if code == 'custom' and not (profile.background and profile.bg_palette):
            raise Http404
        profile.theme = code
        profile.save(update_fields=['theme'])
    return set_theme_cookie(JsonResponse({'ok': True, 'theme': code}), code)


# ---------- Odatlar (checklist) ----------
def _streak(done_dates, day):
    """Tanlangan kundan orqaga ketma-ket 'qildim' kunlari soni (bugun hali belgilanmagan bo'lsa, kechadan)."""
    cur = day if day in done_dates else day - datetime.timedelta(days=1)
    n = 0
    while cur in done_dates:
        n += 1
        cur -= datetime.timedelta(days=1)
    return n


@login_required
def habits_page(request):
    today = timezone.localdate()
    day = parse_date(request.GET.get('d', '') or '') or today
    if day > today:
        day = today
    days = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]

    dreams = (Dream.objects.filter(user=request.user, habits__isnull=False).distinct()
              .prefetch_related('habits__logs').order_by('-created_at'))
    cards = []
    total_done = total_all = 0
    for dream in dreams:
        habits = []
        done_count = 0
        for h in dream.habits.all():
            logs = {l.date: l.done for l in h.logs.all()}
            status = None if day not in logs else ('done' if logs[day] else 'missed')
            if status == 'done':
                done_count += 1
            habits.append({
                'id': h.pk, 'title': h.title, 'status': status,
                'week': [{'date': d, 'status': None if d not in logs else ('done' if logs[d] else 'missed')} for d in days],
                'streak': _streak({d for d, v in logs.items() if v}, day),
            })
        total = len(habits)
        total_done += done_count
        total_all += total
        cards.append({'dream': dream, 'habits': habits, 'done': done_count, 'total': total,
                      'percent': round(done_count * 100 / total) if total else 0})
    return render(request, 'dreams/habits.html', {
        'cards': cards, 'day': day, 'today': today, 'days': days,
        'total_done': total_done, 'total_all': total_all,
        'total_percent': round(total_done * 100 / total_all) if total_all else 0,
    })


@login_required
@require_POST
def habit_mark(request, pk):
    habit = get_object_or_404(Habit, pk=pk, dream__user=request.user)
    today = timezone.localdate()
    day = parse_date(request.POST.get('date', '') or '') or today
    if day > today:
        day = today
    wanted = request.POST.get('status')
    if wanted not in ('done', 'missed'):
        raise Http404
    log = HabitLog.objects.filter(habit=habit, date=day).first()
    if log and log.done == (wanted == 'done'):
        log.delete()  # shu tugma yana bosilsa, belgi olib tashlanadi
        status = None
    else:
        HabitLog.objects.update_or_create(habit=habit, date=day, defaults={'done': wanted == 'done'})
        status = wanted
    dream_total = habit.dream.habits.count()
    dream_done = HabitLog.objects.filter(habit__dream=habit.dream, date=day, done=True).count()
    if request.headers.get('X-Requested-With') == 'fetch':
        return JsonResponse({'status': status, 'dream_done': dream_done, 'dream_total': dream_total,
                             'percent': round(dream_done * 100 / dream_total) if dream_total else 0})
    return redirect(f"{reverse('habits')}?d={day.isoformat()}")


# ---------- O'z rasmini fon qilish ----------
BG_MAX_MB = 15
BG_FORMATS = {'JPEG': 'jpg', 'PNG': 'png', 'WEBP': 'webp'}


@login_required
@require_POST
def background_upload(request):
    """Foydalanuvchi rasmini fon qiladi va sayt ranglarini shu rasmdan oladi."""
    lang = get_prefs(request)['lang']

    def fail(message):
        return JsonResponse({'ok': False, 'error': tr(message, lang)}, status=400)

    upload = request.FILES.get('background')
    if not upload:
        return fail("Rasm tanlanmadi.")
    if upload.size > BG_MAX_MB * 1024 * 1024:
        return fail("Rasm hajmi 15 MB dan oshmasligi kerak.")
    data = upload.read()
    try:
        img = Image.open(io.BytesIO(data))
        fmt = img.format
        img.verify()
        if fmt not in BG_FORMATS:
            raise ValueError(fmt)
        palette = extract_palette(data)
    except Exception:
        return fail("Faqat JPG, PNG yoki WEBP rasm yuklang.")

    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.background:
        profile.background.delete(save=False)
    profile.background.save(f"{secrets.token_hex(8)}.{BG_FORMATS[fmt]}", ContentFile(data), save=False)
    profile.bg_palette = palette
    profile.theme = 'custom'
    profile.save()
    url = profile.background.url
    response = JsonResponse({
        'ok': True, 'url': url, 'css': custom_theme_css(url, palette),
        'message': tr("Rasm yuklandi, sayt ranglari unga moslashdi.", lang),
    })
    return set_theme_cookie(response, 'custom')


@login_required
@require_POST
def background_remove(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.background:
        profile.background.delete(save=False)
    profile.background = ''
    profile.bg_palette = {}
    if profile.theme == 'custom':
        profile.theme = 'night'
    profile.save()
    return set_theme_cookie(JsonResponse({'ok': True, 'theme': profile.theme}), profile.theme)


class PasswordChange(auth_views.PasswordChangeView):
    """Parolni o'zgartirish (Profil → Parolni o'zgartirish)."""
    template_name = 'registration/password_change.html'
    success_url = reverse_lazy('profile_edit')

    def form_valid(self, form):
        messages.success(self.request, T(self.request, "Parol o'zgartirildi."))
        return super().form_valid(form)


# ---------- Shukurlar ----------
MONTHS = ['Yanvar', 'Fevral', 'Mart', 'Aprel', 'May', 'Iyun', 'Iyul', 'Avgust', 'Sentabr', 'Oktabr', 'Noyabr', 'Dekabr']


def _int_or_none(value, lo, hi):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    return n if lo <= n <= hi else None


@login_required
def gratitude_list(request):
    base = Gratitude.objects.filter(user=request.user)
    qs = base.prefetch_related('images')
    q = (request.GET.get('q') or '').strip()
    year = _int_or_none(request.GET.get('year'), 1900, 2200)
    month = _int_or_none(request.GET.get('month'), 1, 12)
    if q:
        qs = _text_search(qs, q, ('title', 'text'))
    if year:
        qs = qs.filter(happened_at__year=year)
    if month:
        qs = qs.filter(happened_at__month=month)
    page, qs_str = paginate(request, qs, per_page=20)
    groups = []
    for g in page.object_list:
        dt = timezone.localtime(g.happened_at)
        key = (dt.year, dt.month)
        if not groups or groups[-1]['key'] != key:
            groups.append({'key': key, 'year': dt.year, 'month': MONTHS[dt.month - 1], 'entries': []})
        groups[-1]['entries'].append(g)
    years = sorted({d.year for d in base.datetimes('happened_at', 'year')}, reverse=True)
    return render(request, 'dreams/gratitude_list.html', {
        'groups': groups, 'page': page, 'qs_str': qs_str, 'q': q, 'year': year, 'month': month, 'years': years,
        'months': list(enumerate(MONTHS, 1)), 'total': base.count(), 'shown': page.paginator.count,
    })


def _combine(cd):
    return timezone.make_aware(datetime.datetime.combine(cd['date'], cd['time']))


def _save_gratitude_images(gratitude, files):
    for f in files:
        GratitudeImage.objects.create(gratitude=gratitude, image=f)


@login_required
def gratitude_add(request):
    now = timezone.localtime()
    form = GratitudeForm(request.POST or None, request.FILES or None,
                         initial={'date': now.date(), 'time': now.strftime('%H:%M')})
    if request.method == 'POST' and form.is_valid():
        cd = form.cleaned_data
        try:
            with transaction.atomic():
                g = Gratitude.objects.create(user=request.user, title=cd['title'], text=cd['text'], happened_at=_combine(cd))
                _save_gratitude_images(g, cd['images'])
        except Exception:
            logger.exception('Shukrni saqlashda xato')
            messages.error(request, T(request, "Saqlanmadi. Qayta urinib ko'ring."))
            return render(request, 'dreams/gratitude_form.html', {'form': form, 'gratitude': None})
        messages.success(request, T(request, "Alhamdulillah! Shukr saqlandi 🌼"))
        return redirect('gratitude_list')
    return render(request, 'dreams/gratitude_form.html', {'form': form, 'gratitude': None})


@login_required
def gratitude_edit(request, pk):
    g = get_object_or_404(Gratitude, pk=pk, user=request.user)
    removing = {int(x) for x in request.POST.getlist('remove_image') if x.isdigit()} if request.method == 'POST' else set()
    existing = g.images.exclude(pk__in=removing).count()
    local = timezone.localtime(g.happened_at)
    form = GratitudeForm(request.POST or None, request.FILES or None, existing_count=existing,
                         initial={'title': g.title, 'text': g.text, 'date': local.date(), 'time': local.strftime('%H:%M')})
    if request.method == 'POST' and form.is_valid():
        cd = form.cleaned_data
        try:
            with transaction.atomic():
                g.title, g.text, g.happened_at = cd['title'], cd['text'], _combine(cd)
                g.save()
                for img in g.images.filter(pk__in=removing):
                    img.image.delete(save=False)
                    img.delete()
                _save_gratitude_images(g, cd['images'])
        except Exception:
            logger.exception('Shukrni yangilashda xato')
            messages.error(request, T(request, "Saqlanmadi. Qayta urinib ko'ring."))
            return render(request, 'dreams/gratitude_form.html', {'form': form, 'gratitude': g})
        messages.success(request, T(request, "Saqlandi."))
        return redirect('gratitude_list')
    return render(request, 'dreams/gratitude_form.html', {'form': form, 'gratitude': g})


@login_required
@require_POST
def gratitude_delete(request, pk):
    g = get_object_or_404(Gratitude, pk=pk, user=request.user)
    for img in g.images.all():
        img.image.delete(save=False)
    g.delete()
    messages.success(request, T(request, "O'chirildi."))
    return redirect('gratitude_list')


# ---------- Maqsadlar ----------
@login_required
def goal_list(request):
    base = Goal.objects.filter(user=request.user)
    show = request.GET.get('show')
    qs = base.filter(done=show == 'done') if show in ('done', 'active') else base
    page, qs_str = paginate(request, qs.prefetch_related('steps'), per_page=20)
    total, done = base.count(), base.filter(done=True).count()
    return render(request, 'dreams/goal_list.html', {
        'page': page, 'qs_str': qs_str, 'show': show, 'total': total, 'done': done,
        'percent': round(done * 100 / total) if total else 0,
    })


@login_required
def goal_form(request, pk=None):
    goal = get_object_or_404(Goal, pk=pk, user=request.user) if pk else Goal(user=request.user)
    form = GoalForm(request.POST or None, request.FILES or None, instance=goal)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, T(request, "Saqlandi."))
        return redirect('goal_list')
    return render(request, 'dreams/goal_form.html', {'form': form, 'pk': pk})


@login_required
@require_POST
def goal_toggle(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    goal.done = not goal.done
    goal.save(update_fields=['done'])
    return redirect('goal_list')


@login_required
@require_POST
def goal_delete(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    if goal.image:
        goal.image.delete(save=False)
    goal.delete()
    return redirect('goal_list')


def _back_to_goal(pk):
    return redirect(f"{reverse('goal_list')}#goal-{pk}")


@login_required
@require_POST
def step_add(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    text = request.POST.get('text', '').strip()[:200]
    if text:
        goal.steps.create(text=text)
    return _back_to_goal(pk)


@login_required
@require_POST
def step_toggle(request, pk):
    step = get_object_or_404(GoalStep, pk=pk, goal__user=request.user)
    step.done = not step.done
    step.save(update_fields=['done'])
    return _back_to_goal(step.goal_id)


@login_required
@require_POST
def step_delete(request, pk):
    step = get_object_or_404(GoalStep, pk=pk, goal__user=request.user)
    goal_id = step.goal_id
    step.delete()
    return _back_to_goal(goal_id)


BOARD_NOTES = [
    ("Orzularim sari qadam-baqadam", "pink"), ("Bugun intizom, ertaga erkinlik", "black"),
    ("Kichik qadamlar, katta o'zgarishlar", "cream"), ("Rejasiz maqsad shunchaki orzu", "beige"),
    ("Mukammallik emas, olg'a siljish", "sage"), ("Jim ishla, natija o'zi gapirsin", "black"),
]


@login_required
def dream_board(request):
    """Orzular taxtasi: rasmlar, qog'ozchalar va maqsadlar bitta devorda."""
    cards = []
    for dream in Dream.objects.filter(user=request.user).prefetch_related('images'):
        images = list(dream.images.all())
        for image in images or [None]:
            cards.append({'dream': dream, 'image': image})
    # Har ikki orzudan keyin bitta shior qog'ozi
    items = []
    for i in range(max(len(cards), len(BOARD_NOTES) * 2)):
        if i < len(cards):
            items.append(cards[i])
        if i % 2 == 1 and i // 2 < len(BOARD_NOTES):
            text, color = BOARD_NOTES[i // 2]
            items.append({'note': text, 'color': color})
    return render(request, 'dreams/board.html', {
        'items': items, 'goals': Goal.objects.filter(user=request.user)[:6],
    })
