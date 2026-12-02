from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from .models import Post


def feed(request):
    error = ""

    if request.method == "POST":
        text = request.POST.get("text", "").strip()

        if not request.user.is_authenticated:
            return redirect("login")
        elif not text:
            error = "Write a post first."
        elif len(text) > 280:
            error = "Your post must be under 280 characters."
        else:
            Post.objects.create(author=request.user.username, text=text)
            return redirect("/")

    posts = Post.objects.all().order_by("-created_at")
    return render(request, "pages/feed.html", {"posts": posts, "error": error})


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
    else:
        form = UserCreationForm()

    return render(request, "pages/register.html", {"form": form})
