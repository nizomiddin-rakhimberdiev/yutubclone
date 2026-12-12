from django.contrib import admin

from .models import Channel


@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "videos_total", "created_at")
    search_fields = ("name", "description", "owner__username")
    list_select_related = ("owner",)
    readonly_fields = ("created_at",)

    @admin.display(description="Videolar")
    def videos_total(self, obj):
        return obj.videos.count()
