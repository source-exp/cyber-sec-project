from django.db import models


class Post(models.Model):
    author = models.CharField(max_length=50)
    text = models.CharField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text
