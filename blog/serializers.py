from rest_framework import serializers
from rest_framework.fields import ReadOnlyField

from .models import Post,Tag,Comment

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id','name','slug']


class PostSerializer(serializers.ModelSerializer):
    author_username = ReadOnlyField(source="author.username")
    class Meta:
        model = Post
        fields = ['title','slug','body','author','status','tags','author_username','created_at','updated_at']
        read_only_fields = ('author_username', 'slug')

class CommentSerializer(serializers.ModelSerializer):
    author_username = ReadOnlyField(source="author.username")
    class Meta:
        model = Comment
        fields = ['id','is_approved','author_username','post','body','created_at']
        read_only_fields = ('author_username',)
    def update(self, instance, validated_data):
        user = self.context.get('request').user
        if 'is_approved' in validated_data and user != instance.post.author and not user.is_staff:
            validated_data.pop('is_approved')
        return super().update(instance,validated_data)

