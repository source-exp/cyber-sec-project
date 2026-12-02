from django.test import TestCase
from .models import Post


class FeedTest(TestCase):
    def test_feed_shows_posts(self):
        Post.objects.create(author="alice", text="First post")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First post")

    def test_post_can_be_added(self):
        response = self.client.post("/", {"author": "alice", "text": "Hello!"})

        self.assertRedirects(response, "/")
        self.assertTrue(Post.objects.filter(author="alice", text="Hello!").exists())

    def test_empty_post_is_not_added(self):
        response = self.client.post("/", {"author": "", "text": ""})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter your name and a post.")
        self.assertEqual(Post.objects.count(), 0)
