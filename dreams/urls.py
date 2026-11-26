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
    path('duolar/', views.duolar, name='duolar'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('u/<str:username>/', views.profile, name='profile'),
]
