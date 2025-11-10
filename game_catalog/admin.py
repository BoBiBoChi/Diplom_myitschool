from django.contrib import admin
from .models import Game, GameImage, Review

class GameImageInline(admin.TabularInline):
    model = GameImage
    extra = 1

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'release_date')
    inlines = [GameImageInline]
    save_as = True

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('game', 'author', 'rating', 'pub_date')

