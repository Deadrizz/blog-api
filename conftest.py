import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from model_bakery import baker

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def get_user(db):
    User = get_user_model()
    return User.objects.create_user(username='testuser',password='password12345')

@pytest.fixture
def post_factory(db):
    def create_post(**kwargs):
        post = baker.make('blog.Post',**kwargs)
        return post
    return create_post

@pytest.fixture
def comment_factory(db):
    def create_comment(**kwargs):
        return baker.make('blog.Comment',**kwargs)
    return create_comment