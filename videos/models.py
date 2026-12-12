import os
import uuid

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse

from .validators import (
    ALLOWED_IMAGE_EXTENSIONS,
    validate_thumbnail_size,
    validate_video_file,
)


def _random_name(folder, filename):
    """Foydalanuvchi bergan fayl nomini ishlatmaymiz — tasodifiy UUID nom beramiz."""
    ext = os.path.splitext(filename)[1].lower()
    return f"{folder}/{uuid.uuid4().hex}{ext}"


def video_upload_path(instance, filename):
    return _random_name("videos", filename)


def thumbnail_upload_path(instance, filename):
    return _random_name("thumbnails", filename)


class Video(models.Model):
    channel = models.ForeignKey(
        "channels.Channel",
        on_delete=models.CASCADE,
        related_name="videos",
        verbose_name="Kanal",
    )
    title = models.CharField("Sarlavha", max_length=150)
    description = models.TextField("Tavsif", max_length=5000)
    video_file = models.FileField(
        "Video fayl", upload_to=video_upload_path, validators=[validate_video_file]
    )
    thumbnail = models.ImageField(
        "Muqova rasmi (ixtiyoriy)",
        upload_to=thumbnail_upload_path,
        blank=True,
        validators=[
            FileExtensionValidator(ALLOWED_IMAGE_EXTENSIONS),
            validate_thumbnail_size,
        ],
    )
    # Tez ko'rsatish uchun denormalizatsiya qilingan hisoblagich.
    # Haqiqiy manba — VideoView jadvali.
    views_count = models.PositiveIntegerField("Ko'rishlar soni", default=0, editable=False)
    created_at = models.DateTimeField("Yuklangan vaqt", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Video"
        verbose_name_plural = "Videolar"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("videos:detail", args=[self.pk])

    def is_owned_by(self, user):
        return user.is_authenticated and self.channel.owner_id == user.pk


class Like(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes"
    )
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Like"
        verbose_name_plural = "Like'lar"
        constraints = [
            # Bir foydalanuvchi bitta videoga faqat bitta like bera oladi.
            models.UniqueConstraint(fields=["user", "video"], name="unique_like_per_user"),
        ]

    def __str__(self):
        return f"{self.user} ♥ {self.video}"


class VideoView(models.Model):
    """
    Video ko'rilishlarini qayd etadi.

    * Login qilgan foydalanuvchi — `user` bo'yicha bitta yozuv.
    * Anonim foydalanuvchi — `session_key` bo'yicha bitta yozuv.
    Unikallik cheklovlari takroriy hisoblashni ma'lumotlar bazasi darajasida ham oldini oladi.
    """

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="view_records")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="video_views",
    )
    session_key = models.CharField(max_length=40, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ko'rish"
        verbose_name_plural = "Ko'rishlar"
        constraints = [
            models.UniqueConstraint(
                fields=["video", "user"],
                condition=models.Q(user__isnull=False),
                name="unique_view_per_user",
            ),
            models.UniqueConstraint(
                fields=["video", "session_key"],
                condition=models.Q(user__isnull=True),
                name="unique_view_per_session",
            ),
        ]

    def __str__(self):
        viewer = self.user or f"anonim:{self.session_key[:8]}"
        return f"{viewer} → {self.video}"
