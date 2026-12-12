from django.db import IntegrityError, transaction
from django.db.models import F

from .models import Like, Video, VideoView


def register_view(request, video):
    """
    Videoning ko'rilishini qayd etadi va faqat birinchi marta hisoblaydi.

    Login qilgan foydalanuvchi `user` bo'yicha, anonim foydalanuvchi esa
    session kaliti bo'yicha aniqlanadi. Qaytaradi: yangi view qo'shildimi (bool).
    """
    if request.user.is_authenticated:
        lookup = {"user": request.user}
    else:
        if not request.session.session_key:
            request.session.save()  # Anonim foydalanuvchi uchun session yaratamiz
        lookup = {"user": None, "session_key": request.session.session_key}

    try:
        with transaction.atomic():
            _, created = VideoView.objects.get_or_create(video=video, **lookup)
    except IntegrityError:  # Parallel so'rovlar bir vaqtda yozmoqchi bo'lsa
        created = False

    if created:
        Video.objects.filter(pk=video.pk).update(views_count=F("views_count") + 1)
        video.views_count += 1
    return created


def toggle_like(user, video):
    """Like qo'yadi yoki qaytarib oladi. Qaytaradi: (liked, likes_count)."""
    deleted, _ = Like.objects.filter(user=user, video=video).delete()
    liked = False
    if not deleted:
        try:
            with transaction.atomic():
                Like.objects.create(user=user, video=video)
        except IntegrityError:
            pass  # Boshqa so'rov allaqachon yaratgan
        liked = True
    return liked, video.likes.count()
