from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from comments.forms import CommentForm

from .forms import VideoForm
from .models import Video
from .services import register_view, toggle_like

VIDEOS_PER_PAGE = 24


def home(request):
    videos = Video.objects.select_related("channel")
    query = request.GET.get("q", "").strip()
    if query:
        videos = videos.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(channel__name__icontains=query)
        )
    page = Paginator(videos, VIDEOS_PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "videos/home.html", {"page_obj": page, "query": query})


def video_detail(request, pk):
    video = get_object_or_404(Video.objects.select_related("channel__owner"), pk=pk)
    register_view(request, video)

    user_liked = (
        request.user.is_authenticated and video.likes.filter(user=request.user).exists()
    )
    comments = video.comments.select_related("author")
    related_videos = (
        Video.objects.select_related("channel").exclude(pk=video.pk)[:12]
    )
    context = {
        "video": video,
        "likes_count": video.likes.count(),
        "user_liked": user_liked,
        "comments": comments,
        "comment_form": CommentForm(),
        "related_videos": related_videos,
        "is_owner": video.is_owned_by(request.user),
    }
    return render(request, "videos/detail.html", context)


@login_required
def video_upload(request):
    channel = getattr(request.user, "channel", None)
    if channel is None:
        messages.info(request, "Video joylash uchun avval kanal yarating.")
        return redirect("channels:create")

    if request.method == "POST":
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.channel = channel  # Video har doim joriy foydalanuvchi kanaliga bog'lanadi
            video.save()
            messages.success(request, "Video muvaffaqiyatli joylandi!")
            return redirect(video)
    else:
        form = VideoForm()
    return render(request, "videos/upload.html", {"form": form, "channel": channel})


@login_required
@require_POST
def video_delete(request, pk):
    # Faqat video egasi o'chira oladi — boshqalar uchun 404.
    video = get_object_or_404(Video, pk=pk, channel__owner=request.user)
    channel_url = video.channel.get_absolute_url()
    title = video.title
    video.delete()
    messages.success(request, f"“{title}” videosi o'chirildi.")
    return redirect(channel_url)


@require_POST
def video_like(request, pk):
    if not request.user.is_authenticated:
        login_url = f"{reverse('accounts:login')}?next={reverse('videos:detail', args=[pk])}"
        return JsonResponse(
            {"error": "Like bosish uchun tizimga kiring.", "login_url": login_url}, status=401
        )
    video = get_object_or_404(Video, pk=pk)
    liked, likes_count = toggle_like(request.user, video)
    return JsonResponse({"liked": liked, "likes_count": likes_count})


@login_required
def liked_videos(request):
    videos = (
        Video.objects.select_related("channel")
        .filter(likes__user=request.user)
        .order_by("-likes__created_at")
    )
    return render(request, "videos/liked.html", {"videos": videos})


def trending(request):
    videos = (
        Video.objects.select_related("channel")
        .annotate(num_likes=Count("likes"))
        .order_by("-views_count", "-num_likes", "-created_at")[:VIDEOS_PER_PAGE]
    )
    return render(request, "videos/trending.html", {"videos": videos})
