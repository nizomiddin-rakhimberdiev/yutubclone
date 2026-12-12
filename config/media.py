"""
Development uchun media fayllarni beruvchi view.

Django'ning standart `static.serve` view'i HTTP Range so'rovlarini qo'llab-quvvatlamaydi,
shu sababli brauzer video'ni oldinga o'tkaza olmaydi (Safari esa umuman ijro etmaydi).
Bu view faqat DEBUG rejimida ulanadi; production'da media fayllarni Nginx kabi
web-server beradi.
"""
import mimetypes
import os
import re

from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.utils._os import safe_join

mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("video/webm", ".webm")
mimetypes.add_type("video/ogg", ".ogv")
mimetypes.add_type("video/ogg", ".ogg")
mimetypes.add_type("video/quicktime", ".mov")
mimetypes.add_type("image/webp", ".webp")

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")
CHUNK_SIZE = 64 * 1024


def _read_range(path, start, length):
    with open(path, "rb") as f:
        f.seek(start)
        remaining = length
        while remaining > 0:
            data = f.read(min(CHUNK_SIZE, remaining))
            if not data:
                break
            remaining -= len(data)
            yield data


def serve_media(request, path):
    try:
        full_path = safe_join(settings.MEDIA_ROOT, path)
    except SuspiciousFileOperation:
        raise Http404("Fayl topilmadi")
    if not os.path.isfile(full_path):
        raise Http404("Fayl topilmadi")

    size = os.path.getsize(full_path)
    content_type = mimetypes.guess_type(full_path)[0] or "application/octet-stream"
    match = RANGE_RE.fullmatch(request.headers.get("Range", "").strip())

    if not match or match.groups() == ("", ""):
        response = FileResponse(open(full_path, "rb"), content_type=content_type)
        response["Accept-Ranges"] = "bytes"
        return response

    start_str, end_str = match.groups()
    if start_str == "":  # "bytes=-500" -> oxirgi 500 bayt
        start = max(size - int(end_str), 0)
        end = size - 1
    else:
        start = int(start_str)
        end = min(int(end_str), size - 1) if end_str else size - 1

    if start >= size or start > end:
        response = HttpResponse(status=416)
        response["Content-Range"] = f"bytes */{size}"
        return response

    length = end - start + 1
    response = StreamingHttpResponse(
        _read_range(full_path, start, length), status=206, content_type=content_type
    )
    response["Content-Length"] = str(length)
    response["Content-Range"] = f"bytes {start}-{end}/{size}"
    response["Accept-Ranges"] = "bytes"
    return response
