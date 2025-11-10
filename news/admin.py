from django.contrib import admin
from .models import News, Comment

class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'pub_date', 'views', 'game')
    list_filter = ('pub_date',)
    search_fields = ('title', 'content')
    readonly_fields = ('views',)
    save_as = True

admin.site.register(News, NewsAdmin)
admin.site.register(Comment)
