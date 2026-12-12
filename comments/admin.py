from django.contrib import admin

from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("short_text", "author", "video", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "author__username", "video__title")
    list_select_related = ("author", "video")

    @admin.display(description="Izoh")
    def short_text(self, obj):
        return obj.text[:60]
