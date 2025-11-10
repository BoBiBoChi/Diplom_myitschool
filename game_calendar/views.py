from django.shortcuts import render
from .models import Release
from datetime import date, timedelta
import calendar

def release_calendar(request, year=None, month=None):
    today = date.today()
    if year is None:
        year = today.year
    if month is None:
        month = today.month

    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    releases = Release.objects.filter(date__range=(first_day, last_day)).order_by('date')

    weeks = []
    week_start = first_day
    while week_start <= last_day:
        week_end = week_start + timedelta(days=6 - week_start.weekday())
        if week_end > last_day:
            week_end = last_day
        week_releases = releases.filter(date__range=(week_start, week_end))
        weeks.append({'start': week_start, 'end': week_end, 'releases': week_releases})
        week_start = week_end + timedelta(days=1)

    prev_month = first_day - timedelta(days=1)
    next_month = last_day + timedelta(days=1)

    MONTH_NAMES_RU = [
        'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
        'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
    ]
    month_name_ru = MONTH_NAMES_RU[first_day.month - 1]

    context = {
        'weeks': weeks,
        'year': year,
        'month': month,
        'month_name': month_name_ru,
        'prev_year': prev_month.year,
        'prev_month': prev_month.month,
        'next_year': next_month.year,
        'next_month': next_month.month,
    }
    return render(request, 'game_calendar/calendar.html', context)





