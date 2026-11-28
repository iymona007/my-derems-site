from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path

from dreams.media import media_file

urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'accounts/login/',
        auth_views.LoginView.as_view(
            template_name='universe/login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Yuklangan rasmlar bazadan beriladi (Render'da disk vaqtinchalik)
    re_path(r'^media/(?P<path>.*)$', media_file),

    path('', include('dreams.urls')),
    path('', include('universe.urls')),
]
