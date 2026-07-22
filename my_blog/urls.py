from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.AllBlogsView.as_view(), name="all_blogs"),
    path("my_blogs", views.MyBlogsView.as_view(), name="my_blogs"),
    path("create", views.CreateBlogView.as_view(), name="create_blog"),
    path("<int:blog_id>", views.BlogDetailView.as_view(), name="detail"),
    path("delete/<int:blog_id>", views.DeleteBlogView.as_view(), name="delete_blog"),
    path("edit/<int:blog_id>", views.EditBlogView.as_view(), name="edit_blog"),
    path('like/<int:blog_id>/', views.LikeBlog.as_view(), name='like_blog'),
]
