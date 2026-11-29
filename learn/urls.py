from django.urls import path

from . import views

urlpatterns = [
    path('learn/', views.home, name='learn_home'),

    path('learn/languages/', views.languages, name='learn_languages'),
    path('learn/languages/<int:pk>/', views.language_detail, name='learn_language'),
    path('learn/languages/<int:pk>/edit/', views.language_edit, name='learn_language_edit'),
    path('learn/languages/<int:pk>/delete/', views.language_delete, name='learn_language_delete'),
    path('learn/switch/<int:pk>/', views.switch_language, name='learn_switch'),

    path('learn/add/', views.add_info, name='learn_add'),
    path('learn/add/<int:tag_id>/', views.add_entry, name='learn_add_entry'),

    path('learn/words/', views.words, name='learn_words'),
    path('learn/words/<int:pk>/edit/', views.word_edit, name='learn_word_edit'),
    path('learn/words/<int:pk>/delete/', views.word_delete, name='learn_word_delete'),
    path('learn/words/<int:pk>/toggle/', views.word_toggle, name='learn_word_toggle'),

    path('learn/notes/', views.notes, name='learn_notes'),
    path('learn/notes/<int:pk>/edit/', views.note_edit, name='learn_note_edit'),
    path('learn/notes/<int:pk>/delete/', views.note_delete, name='learn_note_delete'),

    path('learn/test/', views.test_home, name='learn_test'),
    path('learn/test/start/', views.test_start, name='learn_test_start'),
    path('learn/test/<int:pk>/answer/', views.test_answer, name='learn_test_answer'),
    path('learn/test/<int:pk>/finish/', views.test_finish, name='learn_test_finish'),
    path('learn/test/<int:pk>/result/', views.test_result, name='learn_test_result'),

    path('learn/stickers/', views.stickers, name='learn_stickers'),
    path('learn/stickers/new/', views.sticker_create, name='learn_sticker_new'),
    path('learn/stickers/<int:pk>/edit/', views.sticker_edit, name='learn_sticker_edit'),
    path('learn/stickers/<int:pk>/delete/', views.sticker_delete, name='learn_sticker_delete'),

    path('learn/stats/', views.stats, name='learn_stats'),
    path('learn/heartbeat/', views.heartbeat, name='learn_heartbeat'),
    path('learn/notifications/read/', views.notifications_read, name='learn_notifications_read'),
]
