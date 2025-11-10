from django.db import models
from django.contrib.auth.models import User
from ckeditor.fields import RichTextField
from multiselectfield import MultiSelectField

class Game(models.Model):
    GENRE_CHOICES = [
        ('Экшен', 'Экшен'),
        ('Приключения', 'Приключения'),
        ('РПГ', 'РПГ'),
        ('Хоррор', 'Хоррор'),
        ('Стратегия', 'Стратегия'),
        ('Симулятор', 'Симулятор'),
        ('Гоночные', 'Гоночные'),
        ('Файтинг', 'Файтинг'),
        ('Пазл', 'Пазл'),
        ('Спортивные', 'Спортивные'),
    ]

    PLATFORM_CHOICES = [
        ('PC', 'PC'),
        ('PS5', 'PS5'),
        ('PS4', 'PS4'),
        ('Xbox Series X', 'Xbox Series X'),
        ('Xbox One', 'Xbox One'),
        ('Switch', 'Switch'),
        ('Mobile', 'Mobile'),
    ]

    title = models.CharField(max_length=200)
    genre = MultiSelectField(choices=GENRE_CHOICES, blank=True, null=True)
    platforms = MultiSelectField(choices=PLATFORM_CHOICES, blank=True, null=True)
    release_date = models.DateField(blank=True, null=True)
    description = RichTextField()
    image = models.ImageField(upload_to='game_images/', blank=True, null=True)

    def __str__(self):
        return self.title

    def average_rating(self):
        avg = self.reviews.aggregate(avg=models.Avg('rating'))['avg']
        return round(avg, 1) if avg else None

class GameImage(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='screenshots')
    image = models.ImageField(upload_to='game_images/screenshots/')
    alt_text = models.CharField(max_length=150, blank=True, null=True)

    def __str__(self):
        return f"{self.game.title} - {self.id}"

class Review(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    pub_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author.username}: {self.content[:20]}"