from django.shortcuts import render, get_object_or_404
from .models import Blog

def all_blogs(request):
    # blogs = Blog.objects.order_by('-date')[0:1]
    blogs = Blog.objects.all()


    return render(request, 'blogs/all_blogs.html', {"blogs": blogs})

def blog_details(request, blog_id):
    targeted_blog = get_object_or_404(Blog, pk= blog_id)
    data = {
        "targeted_blog": targeted_blog
    }
    return render(request, 'blogs/details.html', data)