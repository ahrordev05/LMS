from django.urls import path
from . import views

urlpatterns = [
    path("", views.RankingListView.as_view(), name="ranking-list"),
    path("me/", views.my_ranking_view, name="my-ranking"),
]
