from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, DeleteView, UpdateView
from django.utils import timezone
from .forms import NewBlogForm, CommentForm
from .models import Blog, Comment, Like
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.http import JsonResponse
from django.shortcuts import get_object_or_404


class AllBlogsView(LoginRequiredMixin, ListView):
    model = Blog
    template_name = 'blogs/all_blogs.html'
    context_object_name = 'blogs'
    login_url = '/auth/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get all blogs
        blogs = context['blogs']
        
        # Get IDs of blogs the user has liked
        if user.is_authenticated:
            liked_blog_ids = Like.objects.filter(
                author=user,
                blog__in=blogs
            ).values_list('blog_id', flat=True)
            context['liked_blog_ids'] = set(liked_blog_ids)
        else:
            context['liked_blog_ids'] = set()
        
        return context


class BlogDetailView(LoginRequiredMixin, DetailView):
    model = Blog
    template_name = 'blogs/details.html'
    context_object_name = 'targeted_blog'
    pk_url_kwarg = 'blog_id'
    login_url = '/auth/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comments.all()
        context['comment_form'] = CommentForm()
        
        user = self.request.user
        if user.is_authenticated:
            context['user_has_liked'] = Like.objects.filter(blog=self.object, author=user).exists()
        else:
            context['user_has_liked'] = False
        context['likes_count'] = Like.objects.filter(blog=self.object).count()
        
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        comment_form = CommentForm(data=request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.blog = self.object
            new_comment.author = request.user
            new_comment.save()
            return redirect('blog:detail', blog_id=self.object.pk)
        else:
            context = self.get_context_data()
            context['comment_form'] = comment_form
            return self.render_to_response(context)


class MyBlogsView(LoginRequiredMixin, ListView):
    model = Blog
    template_name = 'blogs/my_blogs.html'
    context_object_name = 'blogs'
    login_url = '/auth/login/'

    def get_queryset(self):
        return Blog.objects.filter(author=self.request.user)

class CreateBlogView(LoginRequiredMixin, CreateView):
    model = Blog
    template_name = 'blogs/create.html'
    form_class = NewBlogForm
    login_url = '/auth/login/'
    success_url = reverse_lazy('blog:my_blogs')

    def form_valid(self, form):
        blog = form.save(commit=False)
        blog.author = self.request.user
        blog.date = timezone.now()
        blog.save()
        return super().form_valid(form)


class DeleteBlogView(LoginRequiredMixin, DeleteView):
    model = Blog
    pk_url_kwarg = 'blog_id'
    login_url = '/auth/login/'
    success_url = reverse_lazy('blog:my_blogs')


class EditBlogView(LoginRequiredMixin, UpdateView):
    model = Blog
    form_class = NewBlogForm
    template_name = 'blogs/edit.html'
    pk_url_kwarg = 'blog_id'
    login_url = '/auth/login/'

    def get_success_url(self):
        return reverse_lazy('blog:detail', kwargs={'blog_id': self.object.pk})


class LikeBlog(LoginRequiredMixin, View):
    def post(self, request, blog_id):
        blog = get_object_or_404(Blog, pk=blog_id)
        
        like, created = Like.objects.get_or_create(blog=blog, author=request.user)
        
        if not created:
            like.delete()
            liked = False
        else:
            liked = True
        
        return JsonResponse({
            'liked': liked,
            'count': Like.objects.filter(blog=blog).count(),
        })