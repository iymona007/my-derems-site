from django.contrib import admin

from .models import Comment, Dream, DreamImage, Dua, Habit, PastEntry, PastImage, Photo, Profile


class DreamImageInline(admin.TabularInline):
    model = DreamImage
    extra = 0


class HabitInline(admin.TabularInline):
    model = Habit
    extra = 0


@admin.register(Dream)
class DreamAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'custom_category', 'stage', 'visibility', 'created_at')
    list_filter = ('category', 'stage', 'visibility')
    search_fields = ('title', 'description', 'user__username')
    inlines = [DreamImageInline, HabitInline]


class PastImageInline(admin.TabularInline):
    model = PastImage
    extra = 0


@admin.register(PastEntry)
class PastEntryAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'user', 'kind', 'sort_date')
    inlines = [PastImageInline]


admin.site.register(Profile)
admin.site.register(Comment)
admin.site.register(Dua)
admin.site.register(Photo)

from .models import Goal
admin.site.register(Goal)
