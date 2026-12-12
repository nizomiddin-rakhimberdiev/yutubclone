from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ChannelForm
from .models import Channel


def channel_detail(request, pk):
    channel = get_object_or_404(Channel.objects.select_related("owner"), pk=pk)
    videos = channel.videos.all()
    context = {
        "channel": channel,
        "videos": videos,
        "total_views": videos.aggregate(total=Sum("views_count"))["total"] or 0,
        "is_owner": request.user.is_authenticated and channel.owner_id == request.user.pk,
    }
    return render(request, "channels/detail.html", context)


@login_required
def channel_create(request):
    if hasattr(request.user, "channel"):
        messages.info(request, "Sizda allaqachon kanal bor. Har bir foydalanuvchi bitta kanal ochishi mumkin.")
        return redirect(request.user.channel)

    form = ChannelForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        channel = form.save(commit=False)
        channel.owner = request.user
        channel.save()
        messages.success(request, "Kanal yaratildi! Endi birinchi videongizni joylang.")
        return redirect(channel)
    return render(request, "channels/form.html", {"form": form, "is_edit": False})


@login_required
def channel_edit(request):
    channel = getattr(request.user, "channel", None)
    if channel is None:
        return redirect("channels:create")

    form = ChannelForm(request.POST or None, instance=channel)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Kanal ma'lumotlari yangilandi.")
        return redirect(channel)
    return render(request, "channels/form.html", {"form": form, "is_edit": True})


@login_required
def my_channel(request):
    channel = getattr(request.user, "channel", None)
    if channel is None:
        messages.info(request, "Sizda hali kanal yo'q. Keling, uni yaratamiz.")
        return redirect("channels:create")
    return redirect(channel)
