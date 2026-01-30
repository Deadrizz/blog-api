import pytest
from django.contrib.auth import get_user_model

from Blog.conftest import post_factory


@pytest.mark.django_db
def test_anonym_status(get_user,api_client,post_factory):
    user = get_user
    post_1 = post_factory(status='published',author=user)
    post_2 = post_factory(status='draft', author=user)
    response = api_client.get("/api/blog/posts/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['status'] == 'published'



@pytest.mark.django_db
def test_author_sees_published_and_own_details(api_client,post_factory):
    User = get_user_model()
    author = User.objects.create_user(username='author',password='pass123')
    other = User.objects.create_user(username='other',password='pass123')
    post_1 = post_factory(author=author,status='published')
    post_2 = post_factory(author=author,status='draft')
    post_3 = post_factory(author=other,status='draft')
    api_client.force_authenticate(user=author)
    response = api_client.get("/api/blog/posts/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    authors = {item["author_username"] for item in data}
    assert authors == {'author'}
    statuses = {item["status"] for item in data}
    assert statuses == {"published", "draft"}

@pytest.mark.django_db
def test_access_draft_by_slug(post_factory,api_client):
    User = get_user_model()
    author = User.objects.create_user(username='author',password='pass123')
    other = User.objects.create_user(username='other',password='pass123')
    draft_post = post_factory(status='draft',author=author)
    slug = draft_post.slug
    api_client.force_authenticate(user=author)
    response = api_client.get(f'/api/blog/posts/{slug}/')
    assert response.status_code == 200
    api_client.force_authenticate(user=other)
    response = api_client.get(f'/api/blog/posts/{slug}/')
    assert response.status_code == 404
    api_client.force_authenticate(user=None)
    response = api_client.get(f'/api/blog/posts/{slug}/')
    assert response.status_code == 404
