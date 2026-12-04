from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from .models import Post


def feed(request):
    error = ""
    q = request.GET.get("q", "")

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

    if q:
        # Injection: the search term is concatenated into the SQL query.
        posts = Post.objects.raw(
            "SELECT * FROM pages_post WHERE text LIKE '%" + q + "%' ORDER BY created_at DESC"
        )

        # Fixed version:
        # posts = Post.objects.raw(
        #     "SELECT * FROM pages_post WHERE text LIKE %s ORDER BY created_at DESC",
        #     ["%" + q + "%"],
        # )
    else:
        posts = Post.objects.all().order_by("-created_at")

    return render(request, "pages/feed.html", {"posts": posts, "error": error, "q": q})


def delete_post(request, post_id):
    if not request.user.is_authenticated:
        return redirect("login")

    # Broken access control: the post owner is not checked.
    post = get_object_or_404(Post, id=post_id)

    # Fixed version:
    # post = get_object_or_404(Post, id=post_id, author=request.user.username)

    if request.method == "POST":
        post.delete()

    return redirect("/")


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
