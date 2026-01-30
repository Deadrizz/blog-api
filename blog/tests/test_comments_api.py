import pytest
from django.contrib.auth import get_user_model

from Blog.conftest import post_factory, comment_factory


@pytest.mark.django_db
def test_another_user_sees_only_approved(comment_factory,post_factory,api_client):
    User = get_user_model()
    author = User.objects.create_user(username='author', password='pass123')
    other = User.objects.create_user(username='other', password='pass123')
    post = post_factory(author = author,status='published')
    c1 = comment_factory(post=post,is_approved=True,author=other)
    c2 = comment_factory(post=post,is_approved=False,author=other)
    c3 = comment_factory(post=post,is_approved=False, author=other)
    api_client.force_authenticate(user=None)
    response = api_client.get(f'/api/blog/posts/{post.slug}/comments/')
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['is_approved'] == True
    api_client.force_authenticate(user=other)
    response = api_client.get(f'/api/blog/posts/{post.slug}/comments/')
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['is_approved'] == True


@pytest.mark.django_db
def test_author_sees_all_comm(comment_factory,post_factory,api_client):
    User = get_user_model()
    author_post = User.objects.create_user(username='author', password='pass123')
    other = User.objects.create_user(username='other', password='pass123')
    post = post_factory(author=author_post,status='published')
    c1 = comment_factory(post=post,author=other,is_approved=True)
    c2 = comment_factory(post=post, author=other, is_approved=False)
    c3 = comment_factory(post=post, author=other, is_approved=False)
    api_client.force_authenticate(user=author_post)
    response = api_client.get(f'/api/blog/posts/{post.slug}/comments/')
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    statuses = {item['is_approved'] for item in data}
    assert statuses == {True,False}

@pytest.mark.django_db
def test_author_of_comment_cant_approved_himself(comment_factory,post_factory,api_client):
    User = get_user_model()
    author_post = User.objects.create_user(username='author', password='pass123')
    comment_author = User.objects.create_user(username='other', password='pass123')
    post = post_factory(author=author_post, status='published')
    comment = comment_factory(post=post,author=comment_author,is_approved=False)
    api_client.force_authenticate(user=comment_author)
    data = {"is_approved": True}
    response = api_client.patch(f'/api/blog/posts/{post.slug}/comments/{comment.id}/',data = {"is_approved": True},format='json')
    assert response.status_code == 200
    data = response.json()
    comment.refresh_from_db()
    assert data['is_approved'] == False
    assert comment.is_approved is False