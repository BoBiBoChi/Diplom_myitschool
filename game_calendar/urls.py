from django.urls import path
from . import views

urlpatterns = [
    path('', views.release_calendar, name='release_calendar'),
    path('<int:year>/<int:month>/', views.release_calendar, name='release_calendar_by_month'),
]
