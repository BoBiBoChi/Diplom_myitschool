from django.db import models
from game_catalog.models import Game

class Release(models.Model):
    date = models.DateField()
    games = models.ManyToManyField(Game)

    def __str__(self):
        return str(self.date)