from django.shortcuts import get_object_or_404, render

from .forms import GameFilterForm
from .models import Game

HOME_GAME_COUNT = 6


def games_queryset():
    return Game.objects.select_related("studio").prefetch_related("platform", "categories")


def home(request):
    games = games_queryset().order_by("-release_date")[:HOME_GAME_COUNT]
    return render(request, "game/home.html", {
        "games": games,
        "game_count": Game.objects.count(),
    })


def about(request):
    return render(request, "game/about.html")


def game_list(request):
    form = GameFilterForm(request.GET or None)
    games = form.filter(games_queryset())
    filters = form.active_filters()

    count = len(games)
    summary = f"{count} game{'s' if count != 1 else ''}"
    if filters:
        summary += " matching " + ", ".join(filters)

    return render(request, "game/game_list.html", {
        "form": form,
        "games": games,
        "summary": summary,
        "has_filters": bool(filters),
    })


def game_detail(request, pk):
    game = get_object_or_404(games_queryset(), pk=pk)
    related = (games_queryset()
               .filter(categories__in=game.categories.all())
               .exclude(pk=game.pk)
               .distinct()[:4])
    return render(request, "game/game_detail.html", {
        "game": game,
        "rows": game.detail_rows(),
        "related": related,
    })
