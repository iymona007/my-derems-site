from django.urls import path

from . import views

urlpatterns = [
    path('', views.feed, name='home'),
    path('dreams/new/', views.dream_create, name='dream_create'),
    path('dreams/<int:pk>/', views.dream_detail, name='dream_detail'),
    path('dreams/<int:pk>/edit/', views.dream_edit, name='dream_edit'),
    path('dreams/<int:pk>/delete/', views.dream_delete, name='dream_delete'),
    path('dreams/<int:pk>/like/', views.dream_like, name='dream_like'),
    path('dreams/<int:pk>/comment/', views.comment_add, name='comment_add'),
    path('comments/<int:pk>/delete/', views.comment_delete, name='comment_delete'),

    path('habits/', views.habits_page, name='habits'),
    path('habits/<int:pk>/mark/', views.habit_mark, name='habit_mark'),

    path('shukurlar/', views.gratitude_list, name='gratitude_list'),
    path('shukurlar/add/', views.gratitude_add, name='gratitude_add'),
    path('shukurlar/<int:pk>/edit/', views.gratitude_edit, name='gratitude_edit'),
    path('shukurlar/<int:pk>/delete/', views.gratitude_delete, name='gratitude_delete'),

    path('maqsadlar/', views.goal_list, name='goal_list'),
    path('maqsadlar/add/', views.goal_form, name='goal_add'),
    path('maqsadlar/<int:pk>/edit/', views.goal_form, name='goal_edit'),
    path('maqsadlar/<int:pk>/done/', views.goal_toggle, name='goal_toggle'),
    path('maqsadlar/<int:pk>/delete/', views.goal_delete, name='goal_delete'),

    path('maqsadlar/<int:pk>/qadam/', views.step_add, name='step_add'),
    path('qadam/<int:pk>/done/', views.step_toggle, name='step_toggle'),
    path('qadam/<int:pk>/delete/', views.step_delete, name='step_delete'),

    path('taxta/', views.dream_board, name='dream_board'),

    path('duolar/', views.duolar, name='duolar'),
    path('maslahat/', views.advice_page, name='advice'),
    path('duolar/add/', views.dua_add, name='dua_add'),
    path('duolar/favorites/', views.dua_favorites, name='dua_favorites'),
    path('duolar/<int:pk>/edit/', views.dua_edit, name='dua_edit'),
    path('duolar/<int:pk>/delete/', views.dua_delete, name='dua_delete'),
    path('duolar/<int:pk>/favorite/', views.dua_favorite, name='dua_favorite'),
    path('duolar/<slug:cat>/', views.dua_category, name='dua_category'),

    path('past/', views.past_list, name='past_list'),
    path('past/new/', views.past_add, name='past_add'),
    path('past/<int:pk>/delete/', views.past_delete, name='past_delete'),

    path('album/', views.album, name='album'),
    path('album/upload/', views.album_upload, name='album_upload'),
    path('album/<int:pk>/edit/', views.photo_edit, name='photo_edit'),
    path('album/<int:pk>/delete/', views.photo_delete, name='photo_delete'),

    path('settings/', views.settings_page, name='settings'),
    path('lang/<str:code>/', views.set_language, name='set_language'),
    path('theme/<str:code>/', views.set_theme, name='set_theme'),
    path('settings/background/', views.background_upload, name='background_upload'),
    path('settings/background/remove/', views.background_remove, name='background_remove'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('u/<str:username>/', views.profile, name='profile'),
]
