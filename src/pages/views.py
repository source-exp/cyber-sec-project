from django.shortcuts import redirect, render
from .models import Post


def feed(request):
    error = ""

    if request.method == "POST":
        author = request.POST.get("author", "").strip()
        text = request.POST.get("text", "").strip()

        if not author or not text:
            error = "Enter your name and a post."
        elif len(author) > 50 or len(text) > 280:
            error = "Your name must be under 50 characters and your post under 280."
        else:
            Post.objects.create(author=author, text=text)
            return redirect("/")

    posts = Post.objects.all().order_by("-created_at")
    return render(request, "pages/feed.html", {"posts": posts, "error": error})
