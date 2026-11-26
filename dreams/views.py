from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from universe.services import XP_ACHIEVED, XP_NEW_DREAM, award, today_mission

from django.utils import timezone

from .duas import DUAS
from .quotes import QUOTES
from .choices import CATEGORIES, MOODS, STAGES
from .forms import DreamForm, ProfileForm
from .models import Comment, Dream, DreamImage, Profile

PER_PAGE = 9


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


def paginate(request, queryset):
    page = Paginator(queryset, PER_PAGE).get_page(request.GET.get('page'))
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
        )

    selected = {}
    for field, choices in (('category', CATEGORIES), ('stage', STAGES), ('mood', MOODS)):
        value = request.GET.get(field, '')
        if value in dict(choices):
            qs = qs.filter(**{field: value})
        else:
            value = ''
        selected[field] = value

    dreams, qs_str = paginate(request, qs)
    extra = {}
    if not (q or selected['category'] or selected['stage'] or selected['mood']) and dreams.number == 1:
        extra = home_extras()
    return render(request, 'dreams/feed.html', {
        **extra,
        'dreams': dreams,
        'qs_str': qs_str,
        'q': q,
        'categories': CATEGORIES,
        'stages': STAGES,
        'moods': MOODS,
        'category': selected['category'],
        'stage': selected['stage'],
        'mood': selected['mood'],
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
    form = DreamForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        dream = form.save(commit=False)
        dream.user = request.user
        gained = XP_NEW_DREAM
        if dream.stage == 'achieved':
            dream.achieved_awarded = True
            gained += XP_ACHIEVED
        dream.save()
        save_images(dream, form.cleaned_data['images'])
        award(request.user, gained)
        messages.success(request, f"Orzu joylandi! +{gained} XP ✨")
        return redirect('dream_detail', pk=dream.pk)
    return render(request, 'dreams/dream_form.html', {'form': form, 'dream': None})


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

        if gained:
            award(request.user, gained)
            messages.success(request, f"Tabriklaymiz, orzu amalga oshdi! +{gained} XP 🏆")
        else:
            messages.success(request, "O'zgarishlar saqlandi.")
        return redirect('dream_detail', pk=dream.pk)
    return render(request, 'dreams/dream_form.html', {'form': form, 'dream': dream})


@login_required
def dream_delete(request, pk):
    dream = get_object_or_404(Dream, pk=pk, user=request.user)
    if request.method == 'POST':
        for img in dream.images.all():
            img.image.delete(save=False)
        dream.delete()
        messages.success(request, "Orzu o'chirildi.")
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
        messages.error(request, "Izoh bo'sh bo'lmasligi kerak.")
    elif len(text) > 1000:
        messages.error(request, "Izoh 1000 belgidan oshmasligi kerak.")
    else:
        Comment.objects.create(dream=dream, user=request.user, text=text)
        messages.success(request, "Izoh qo'shildi.")
    return redirect(f"{dream.get_absolute_url()}#comments")


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment.objects.select_related('dream'), pk=pk)
    if request.user.id not in (comment.user_id, comment.dream.user_id):
        raise Http404
    dream = comment.dream
    comment.delete()
    messages.success(request, "Izoh o'chirildi.")
    return redirect(f"{dream.get_absolute_url()}#comments")


# ---------- Profil ----------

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
        messages.success(request, "Profil yangilandi.")
        return redirect('profile', username=request.user.username)
    return render(request, 'dreams/profile_edit.html', {'form': form})


def duolar(request):
    return render(request, 'dreams/duolar.html', {'duas': DUAS})
