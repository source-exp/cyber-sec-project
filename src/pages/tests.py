from django.test import TestCase
from django.contrib.auth.models import User
from .models import Post


class FeedTest(TestCase):
    def test_feed_shows_posts(self):
        Post.objects.create(author="alice", text="First post")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First post")

    def test_search_shows_matching_posts(self):
        Post.objects.create(author="alice", text="First post")
        Post.objects.create(author="bob", text="Another post")

        response = self.client.get("/", {"q": "First"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First post")
        self.assertNotContains(response, "Another post")

    def test_logged_in_user_can_add_post(self):
        user = User.objects.create_user(username="alice", password="test-password-123")
        self.client.force_login(user)

        response = self.client.post("/", {"text": "Hello!"})

        self.assertRedirects(response, "/")
        self.assertTrue(Post.objects.filter(author="alice", text="Hello!").exists())

    def test_user_must_log_in_to_post(self):
        response = self.client.post("/", {"text": "Hello!"})

        self.assertRedirects(response, "/login/")
        self.assertEqual(Post.objects.count(), 0)

    def test_user_can_delete_another_users_post(self):
        alice = User.objects.create_user(username="alice", password="test-password")
        bob_post = Post.objects.create(author="bob", text="Bob's post")
        self.client.force_login(alice)

        response = self.client.post(f"/posts/{bob_post.id}/delete/")

        self.assertRedirects(response, "/")
        self.assertFalse(Post.objects.filter(id=bob_post.id).exists())

    def test_user_can_delete_own_post(self):
        alice = User.objects.create_user(username="alice", password="test-password")
        alice_post = Post.objects.create(author="alice", text="Alice's post")
        self.client.force_login(alice)

        response = self.client.post(f"/posts/{alice_post.id}/delete/")

        self.assertRedirects(response, "/")
        self.assertFalse(Post.objects.filter(id=alice_post.id).exists())

    def test_post_deletion_is_not_logged(self):
        alice = User.objects.create_user(username="alice")
        alice_post = Post.objects.create(author="alice", text="Alice's post")
        self.client.force_login(alice)

        with self.assertNoLogs("security", level="WARNING"):
            response = self.client.post(f"/posts/{alice_post.id}/delete/")

        self.assertRedirects(response, "/")
        self.assertFalse(Post.objects.filter(id=alice_post.id).exists())

    def test_guest_must_log_in_to_delete_a_post(self):
        post = Post.objects.create(author="alice", text="Alice's post")

        response = self.client.post(f"/posts/{post.id}/delete/")

        self.assertRedirects(response, "/login/")
        self.assertTrue(Post.objects.filter(id=post.id).exists())

    def test_empty_post_is_not_added(self):
        user = User.objects.create_user(username="alice", password="test-password-123")
        self.client.force_login(user)
        response = self.client.post("/", {"text": ""})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Write a post first.")
        self.assertEqual(Post.objects.count(), 0)

    def test_long_post_is_not_added(self):
        user = User.objects.create_user(username="alice", password="test-password-123")
        self.client.force_login(user)
        response = self.client.post("/", {"text": "a" * 281})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your post must be under 280 characters.")
        self.assertEqual(Post.objects.count(), 0)

    def test_register_creates_account_and_logs_in(self):
        response = self.client.post("/register/", {
            "username": "alice",
            "password1": "A-long-test-password-123!",
            "password2": "A-long-test-password-123!",
        })

        self.assertRedirects(response, "/")
        self.assertTrue(User.objects.filter(username="alice").exists())
        self.assertContains(self.client.get("/"), "Logged in as alice")
