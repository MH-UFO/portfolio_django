from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()


# Create your models here.
class Blog(models.Model):
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=1000)
    date = models.DateField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blogs')  

    def __str__(self):
        return self.title

class Comment(models.Model):
    blog = models.ForeignKey('Blog', on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.author.username} - {self.blog.title[:20]}'


class Like(models.Model):
    blog = models.ForeignKey('Blog', on_delete=models.CASCADE, related_name='likes')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('blog', 'author')
    
    def __str__(self):
        return f'{self.author.username} liked {self.blog.title[:20]}'
