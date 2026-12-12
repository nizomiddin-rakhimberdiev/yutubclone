from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Video


@receiver(post_delete, sender=Video)
def delete_video_files(sender, instance, **kwargs):
    """Video o'chirilganda uning fayllarini MEDIA_ROOT'dan ham o'chiramiz."""
    if instance.video_file:
        instance.video_file.delete(save=False)
    if instance.thumbnail:
        instance.thumbnail.delete(save=False)
