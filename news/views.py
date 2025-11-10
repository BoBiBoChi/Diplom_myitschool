from django.shortcuts import render, get_object_or_404, redirect
from .models import News, Comment
from .forms import CommentForm
from django.db.models import Count
from django.core.paginator import Paginator

def news_list(request):
    all_news = News.objects.order_by('-pub_date')
    paginator = Paginator(all_news, 11)
    page_number = request.GET.get('page')
    news_page = paginator.get_page(page_number)

    popular_news_list = News.objects.annotate(
        num_comments=Count('comments')
    ).order_by('-num_comments')[:5]

    return render(request, 'news/news_list.html', {
        'news': news_page,
        'popular_news_list': popular_news_list
    })


def news_detail(request, pk):
    news_item = get_object_or_404(News, pk=pk)
    news_item.views += 1
    news_item.save()

    comments = news_item.comments.order_by('-pub_date')

    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news_item
            comment.author = request.user
            comment.save()
            return redirect('news_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'news/news_detail.html', {
        'news_item': news_item,
        'comments': comments,
        'form': form
    })



