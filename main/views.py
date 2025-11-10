from django.shortcuts import render
from news.models import News

def home(request):
    main_news = News.objects.order_by('-pub_date').first()
    other_news = News.objects.exclude(id=main_news.id) if main_news else []
    return render(request, 'main/home.html', {'main_news': main_news, 'other_news': other_news})
