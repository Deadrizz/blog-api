from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Tag(models.Model):
    name = models.CharField(max_length=128,unique=True)
    slug = models.SlugField(max_length=128,unique=True)
    class Meta:
        ordering = ('name',)

    def __str__(self):
        return f"{self.name}"



class Post(models.Model):
    title = models.CharField(max_length=64)
    slug = models.SlugField(max_length=128, unique=True)
    body = models.TextField()
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='posts')
    STATUS_CHOICE = [
        ('draft','Draft'),
        ('published','Published')
    ]
    status = models.CharField(max_length=30,choices=STATUS_CHOICE,default='draft',help_text='Post status')
    tags = models.ManyToManyField(Tag,related_name='posts',blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ('-created_at',)
    def __str__(self):
        return f"{self.title}"


class Comment(models.Model):
    post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name='comments')
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='comments')
    body = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ('-created_at',)
    def __str__(self):
        return f"Comment by {self.author} on {self.post}"