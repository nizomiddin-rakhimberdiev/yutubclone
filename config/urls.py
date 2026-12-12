from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path

from .media import serve_media

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("channel/", include("channels.urls")),
    path("comments/", include("comments.urls")),
    path("", include("videos.urls")),
]

if settings.DEBUG:
    # Development rejimida media fayllarni Range so'rovlari bilan beramiz,
    # shunda video player'da oldinga/orqaga o'tkazish (seek) ishlaydi.
    media_prefix = settings.MEDIA_URL.lstrip("/")
    urlpatterns += [
        re_path(rf"^{media_prefix}(?P<path>.*)$", serve_media, name="media"),
    ]
