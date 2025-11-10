from django.db import models
from django.contrib.auth.models import User
from game_catalog.models import Game
from news.models import News
from django.utils import timezone

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username

class Collection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections')
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} — {self.name}"

class CollectionItem(models.Model):
    ITEM_TYPES = (
        ('game', 'Игра'),
        ('news', 'Новость'),
    )

    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="items")
    item_type = models.CharField(max_length=10, choices=ITEM_TYPES)
    game = models.ForeignKey(Game, on_delete=models.CASCADE, blank=True, null=True)
    news = models.ForeignKey(News, on_delete=models.CASCADE, blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.collection.name} — {self.item_type}"

    @property
    def title(self):
        if self.item_type == "game" and self.game:
            return self.game.title
        if self.item_type == "news" and self.news:
            return self.news.title
        return "Без названия"

    @property
    def link(self):
        if self.item_type == "game" and self.game:
            return f"/games/{self.game.id}/"
        if self.item_type == "news" and self.news:
            return f"/news/{self.news.id}/"
        return "#"