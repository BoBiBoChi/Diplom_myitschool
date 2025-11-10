from django.shortcuts import render
from news.models import News
from game_catalog.models import Game
from django.core.paginator import Paginator

def search_results(request):
    query = request.GET.get('q', '')
    tab = request.GET.get('tab', 'news')

    news_paginated = None
    games_paginated = None

    page_news = request.GET.get('page_news', 1)
    page_games = request.GET.get('page_games', 1)

    if query:
        news_results = News.objects.filter(title__icontains=query).order_by('-pub_date')
        games_results = Game.objects.filter(title__icontains=query).order_by('title')

        paginator_news = Paginator(news_results, 6)
        paginator_games = Paginator(games_results, 6)

        news_paginated = paginator_news.get_page(page_news)
        games_paginated = paginator_games.get_page(page_games)

    context = {
        'query': query,
        'tab': tab,
        'news_results': news_paginated,
        'game_results': games_paginated,
    }
    return render(request, 'search/search_results.html', context)



