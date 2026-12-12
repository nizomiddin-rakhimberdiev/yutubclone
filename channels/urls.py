from django.urls import path

from . import views

app_name = "channels"

urlpatterns = [
    path("me/", views.my_channel, name="mine"),
    path("create/", views.channel_create, name="create"),
    path("edit/", views.channel_edit, name="edit"),
    path("<int:pk>/", views.channel_detail, name="detail"),
]
