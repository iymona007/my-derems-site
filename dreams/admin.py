from django.contrib import admin

from .models import Comment, Dream, DreamImage, Profile


class DreamImageInline(admin.TabularInline):
    model = DreamImage
    extra = 0


@admin.register(Dream)
class DreamAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'stage', 'visibility', 'created_at')
    list_filter = ('category', 'stage', 'visibility')
    search_fields = ('title', 'description', 'user__username')
    inlines = [DreamImageInline]


admin.site.register(Profile)
admin.site.register(Comment)
