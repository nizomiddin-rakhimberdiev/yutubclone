from django.contrib import admin

from .models import Like, Video, VideoView


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "channel", "views_count", "likes_total", "created_at")
    list_filter = ("created_at",)
    search_fields = ("title", "description", "channel__name")
    readonly_fields = ("views_count", "created_at")
    list_select_related = ("channel",)
    date_hierarchy = "created_at"

    @admin.display(description="Like'lar")
    def likes_total(self, obj):
        return obj.likes.count()


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "video", "created_at")
    search_fields = ("user__username", "video__title")
    list_select_related = ("user", "video")


@admin.register(VideoView)
class VideoViewAdmin(admin.ModelAdmin):
    list_display = ("video", "user", "session_key", "created_at")
    list_filter = ("created_at",)
    search_fields = ("video__title", "user__username", "session_key")
    list_select_related = ("user", "video")
