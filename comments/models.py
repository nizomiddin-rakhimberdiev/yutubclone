from django.conf import settings
from django.db import models


class Comment(models.Model):
    video = models.ForeignKey(
        "videos.Video", on_delete=models.CASCADE, related_name="comments", verbose_name="Video"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Muallif",
    )
    text = models.TextField("Izoh", max_length=1000)
    created_at = models.DateTimeField("Yozilgan vaqt", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Izoh"
        verbose_name_plural = "Izohlar"

    def __str__(self):
        return f"{self.author}: {self.text[:40]}"
