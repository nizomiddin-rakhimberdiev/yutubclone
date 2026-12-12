from django.urls import path

from . import views

app_name = "videos"

urlpatterns = [
    path("", views.home, name="home"),
    path("trending/", views.trending, name="trending"),
    path("liked/", views.liked_videos, name="liked"),
    path("upload/", views.video_upload, name="upload"),
    path("watch/<int:pk>/", views.video_detail, name="detail"),
    path("watch/<int:pk>/delete/", views.video_delete, name="delete"),
    path("watch/<int:pk>/like/", views.video_like, name="like"),
]
