from django.shortcuts import render, get_object_or_404, redirect
from .models import Game, Review
from .forms import ReviewForm
from django.db.models import Count, Avg, Q
from django.core.paginator import Paginator
from news.models import News

def games_list(request):
    games_queryset = Game.objects.all().order_by('-release_date')
    selected_platforms = request.GET.getlist('platform')
    selected_genres = request.GET.getlist('genre')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if selected_platforms:
        query = Q()
        for platform in selected_platforms:
            query |= Q(platforms__icontains=platform)
        games_queryset = games_queryset.filter(query)

    if selected_genres:
        query = Q()
        for genre in selected_genres:
            query |= Q(genre__icontains=genre)
        games_queryset = games_queryset.filter(query)

    if date_from:
        games_queryset = games_queryset.filter(release_date__gte=date_from)
    if date_to:
        games_queryset = games_queryset.filter(release_date__lte=date_to)

    paginator = Paginator(games_queryset, 11)
    page_number = request.GET.get('page')
    games = paginator.get_page(page_number)

    for g in games:
        g.average_rating_val = g.average_rating()

    popular_games = Game.objects.annotate(
        num_reviews=Count('reviews'),
        avg_rating=Avg('reviews__rating')
    ).order_by('-num_reviews', '-avg_rating')[:5]

    for g in popular_games:
        g.average_rating_val = round(g.avg_rating, 1) if g.avg_rating else None

    all_platforms = [p[0] for p in Game.PLATFORM_CHOICES]
    all_genres = [g[0] for g in Game.GENRE_CHOICES]

    current_filters = request.GET.copy()
    if 'page' in current_filters:
        current_filters.pop('page')

    return render(request, 'game_catalog/games_list.html', {
        'games': games,
        'popular_games': popular_games,
        'all_platforms': all_platforms,
        'all_genres': all_genres,
        'selected_platforms': selected_platforms,
        'selected_genres': selected_genres,
        'date_from': date_from,
        'date_to': date_to,
        'current_filters': current_filters,
    })

def game_detail(request, pk):
    game = get_object_or_404(Game, pk=pk)
    screenshots = game.screenshots.all()
    reviews = game.reviews.order_by('-pub_date')

    if request.method == 'POST' and request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.game = game
            review.author = request.user
            review.save()
            return redirect('game_detail', pk=pk)
    else:
        form = ReviewForm()

    news_related = News.objects.filter(
        Q(title__icontains=game.title) | Q(content__icontains=game.title)
    ).order_by('-pub_date')

    average_rating = game.average_rating()

    return render(request, 'game_catalog/game_detail.html', {
        'game': game,
        'screenshots': screenshots,
        'reviews': reviews,
        'form': form,
        'average_rating': average_rating,
        'news_related': news_related
    })








