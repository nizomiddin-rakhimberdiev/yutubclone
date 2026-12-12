from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Sum
from django.shortcuts import redirect, render

from .forms import LoginForm, SignUpForm


def signup(request):
    if request.user.is_authenticated:
        return redirect("videos:home")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Xush kelibsiz, {user.username}! Akkauntingiz yaratildi.")
        return redirect("accounts:profile")
    return render(request, "accounts/signup.html", {"form": form})


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


@login_required
def profile(request):
    channel = getattr(request.user, "channel", None)
    stats = {
        "liked": request.user.likes.count(),
        "comments": request.user.comments.count(),
    }
    if channel:
        videos = channel.videos.all()
        stats["videos"] = videos.count()
        stats["views"] = videos.aggregate(total=Sum("views_count"))["total"] or 0
    return render(request, "accounts/profile.html", {"channel": channel, "stats": stats})
