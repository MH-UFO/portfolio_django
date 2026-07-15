from django.db import models

# Create your models here.
class Project(models.Model):
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    image = models.ImageField(upload_to= "portfolio/images/")
    url = models.URLField(blank=True)

## it shows the title of each record as the name of the record in database
    def __str__(self):
        return self.title