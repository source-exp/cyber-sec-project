from django.test import TestCase
from .models import Post


class FeedTest(TestCase):
    def test_feed_shows_posts(self):
        Post.objects.create(author="alice", text="First post")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First post")
