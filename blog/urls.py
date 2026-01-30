from django.urls import path
from .views import PostListCreateAPIView,PostRetrieveUpdateDestroyAPIView,CommentRetrieveUpdateDestroyAPIView,CommentListCreateAPIView,TagListCreateAPIView
urlpatterns = [
    path('posts/',PostListCreateAPIView.as_view(),name='post-list-create'),
    path('posts/<slug:slug>/',PostRetrieveUpdateDestroyAPIView.as_view(),name='post-detail'),
    path("posts/<slug:slug>/comments/", CommentListCreateAPIView.as_view(), name="comment-list-create"),
    path('posts/<slug:slug>/comments/<int:pk>/',CommentRetrieveUpdateDestroyAPIView.as_view(),name='comments-detail'),
    path('tags/',TagListCreateAPIView.as_view(),name='tags-list-create')
]