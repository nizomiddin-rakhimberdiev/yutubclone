"""
Xavfsiz fayl yuklash uchun validatorlar.

Faqat kengaytmaga ishonib bo'lmaydi: `virus.exe` faylini `video.mp4` deb qayta nomlash
mumkin. Shuning uchun kengaytma, hajm va faylning ichki "sehrli baytlari"
(magic bytes / file signature) tekshiriladi.
"""
import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.template.defaultfilters import filesizeformat

ALLOWED_VIDEO_EXTENSIONS = [".mp4", ".m4v", ".mov", ".webm", ".ogv", ".ogg"]
ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]

# ISO base media (mp4/mov) fayllarida 4-8 baytlar oralig'ida box turi turadi.
_ISO_BOX_TYPES = {b"ftyp", b"moov", b"mdat", b"wide", b"free", b"skip"}


def _has_valid_signature(ext, header):
    if ext in (".mp4", ".m4v", ".mov"):
        return header[4:8] in _ISO_BOX_TYPES
    if ext == ".webm":
        return header.startswith(b"\x1a\x45\xdf\xa3")  # EBML (Matroska/WebM)
    if ext in (".ogv", ".ogg"):
        return header.startswith(b"OggS")
    return False


def validate_video_file(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_VIDEO_EXTENSIONS:
        raise ValidationError(
            "Ruxsat etilmagan fayl turi. Ruxsat etilgan formatlar: %(formats)s.",
            params={"formats": ", ".join(ALLOWED_VIDEO_EXTENSIONS)},
            code="invalid_extension",
        )

    if file.size > settings.MAX_VIDEO_UPLOAD_SIZE:
        raise ValidationError(
            "Video hajmi %(max)s dan oshmasligi kerak.",
            params={"max": filesizeformat(settings.MAX_VIDEO_UPLOAD_SIZE)},
            code="file_too_large",
        )

    file.seek(0)
    header = file.read(16)
    file.seek(0)
    if not _has_valid_signature(ext, header):
        raise ValidationError(
            "Fayl haqiqiy video emas yoki shikastlangan.", code="invalid_signature"
        )


def validate_thumbnail_size(file):
    if file.size > settings.MAX_THUMBNAIL_UPLOAD_SIZE:
        raise ValidationError(
            "Rasm hajmi %(max)s dan oshmasligi kerak.",
            params={"max": filesizeformat(settings.MAX_THUMBNAIL_UPLOAD_SIZE)},
            code="file_too_large",
        )
