from django.urls import path
from django.contrib.auth import views as auth_views

from .views import delete_post, feed, register

urlpatterns = [
    path('', feed, name='feed'),
    path('posts/<int:post_id>/delete/', delete_post, name='delete_post'),
    path('register/', register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='pages/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
