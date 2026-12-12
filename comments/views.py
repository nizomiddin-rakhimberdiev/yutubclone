from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from videos.models import Video

from .forms import CommentForm
from .models import Comment


def _comments_url(video):
    return f"{video.get_absolute_url()}#comments"


@login_required
@require_POST
def add_comment(request, video_pk):
    video = get_object_or_404(Video, pk=video_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.video = video
        comment.author = request.user
        comment.save()
        messages.success(request, "Izohingiz qo'shildi.")
    else:
        messages.error(request, " ".join(form.errors.get("text", ["Izoh noto'g'ri."])))
    return redirect(_comments_url(video))


@login_required
@require_POST
def delete_comment(request, pk):
    # Faqat izoh muallifi o'z izohini o'chira oladi.
    comment = get_object_or_404(Comment.objects.select_related("video"), pk=pk, author=request.user)
    video = comment.video
    comment.delete()
    messages.success(request, "Izoh o'chirildi.")
    return redirect(_comments_url(video))
