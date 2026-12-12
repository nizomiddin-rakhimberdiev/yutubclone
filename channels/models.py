from django.conf import settings
from django.db import models
from django.urls import reverse


class Channel(models.Model):
    """Har bir foydalanuvchi faqat bitta kanal ochishi mumkin (OneToOne)."""

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="channel",
        verbose_name="Egasi",
    )
    name = models.CharField("Kanal nomi", max_length=100, unique=True)
    description = models.TextField("Tavsif", max_length=2000, blank=True)
    created_at = models.DateTimeField("Yaratilgan vaqt", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Kanal"
        verbose_name_plural = "Kanallar"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("channels:detail", args=[self.pk])

    @property
    def initial(self):
        return self.name[:1].upper()
