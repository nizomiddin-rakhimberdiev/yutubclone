"""Testlar uchun umumiy yordamchi funksiyalar."""
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from channels.models import Channel

# Minimal, ammo haqiqiy MP4 signaturasiga ega fayl ("ftyp" box).
MP4_BYTES = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom" + b"\x00" * 64


def make_video_file(name="clip.mp4", content=MP4_BYTES, content_type="video/mp4"):
    return SimpleUploadedFile(name, content, content_type=content_type)


def create_user(username="ali", password="Str0ng-pass-123", **extra):
    extra.setdefault("email", f"{username}@example.com")
    return User.objects.create_user(username=username, password=password, **extra)


def create_channel(user, name=None):
    return Channel.objects.create(owner=user, name=name or f"{user.username} kanali")


def create_video(channel, title="Test video", description="Tavsif"):
    from .models import Video

    return Video.objects.create(
        channel=channel, title=title, description=description, video_file=make_video_file()
    )


class MediaTestCase(TestCase):
    """Har bir test klassi uchun vaqtinchalik MEDIA_ROOT."""

    @classmethod
    def setUpClass(cls):
        cls._media_root = tempfile.mkdtemp(prefix="minitube-test-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_root)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_root, ignore_errors=True)
