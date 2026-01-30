from django.shortcuts import get_object_or_404
from rest_framework import generics
from .models import Post,Comment,Tag
from .serializers import PostSerializer,CommentSerializer,TagSerializer
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .permissions import AuthorOrReadOnly,AuthorOrStaffEditCommentOrReadOnly
from django.db.models import Q
from rest_framework.filters import SearchFilter,OrderingFilter


class PostListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [SearchFilter,OrderingFilter]
    search_fields = ['title','body']
    ordering_fields = ['created_at','title']
    def get_queryset(self):
        user = self.request.user
        params = self.request.query_params
        status = params.get('status')
        author = params.get('author')
        tag = params.get('tag')
        if user.is_authenticated:
            qs = Post.objects.filter(Q(status='published') | Q(author=user))
        else:
            qs = Post.objects.filter(status='published')
        if status in params:
            qs = Post.objects.filter(status=status)
        if author in params:
            qs = Post.objects.filter(author__username=author)
        if tag:
            qs = Post.objects.filter(tags__slug=tag)
        return qs
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    lookup_field = 'slug'
    permission_classes = [AuthorOrReadOnly]
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Post.objects.filter(Q(status='published') | Q(author=user))
        return Post.objects.filter(status='published')

class CommentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    def get_post(self):
        slug = self.kwargs['slug']
        post = get_object_or_404(Post,slug=slug)
        return post
    def get_queryset(self):
        post = self.get_post()
        user = self.request.user
        if user.is_anonymous or (user.is_authenticated and post.author != user):
            return post.comments.filter(is_approved=True)
        if user == post.author or user.is_staff:
            return post.comments.all()
    def perform_create(self, serializer):
        post = self.get_post()
        serializer.save(author=self.request.user,post=post)


class CommentRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [AuthorOrStaffEditCommentOrReadOnly]
    def get_post(self):
        slug = self.kwargs['slug']
        return get_object_or_404(Post,slug=slug)
    def get_queryset(self):
        post = self.get_post()
        user = self.request.user
        if user.is_authenticated and (user == post.author or user.is_staff):
            return post.comments.all()
        if user.is_authenticated:
            return post.comments.filter(Q(is_approved=True)| Q(author=user))
        return post.comments.filter(is_approved=True)


class TagListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Tag.objects.all()
    filter_backends = [SearchFilter]
    search_fields = ['name','slug']