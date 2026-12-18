from itertools import cycle

from django import template
from django.utils.html import format_html, format_html_join

register = template.Library()

LOGO_COLORS = ["#4285F4", "#DB4437", "#F4B400", "#4285F4", "#0F9D58",
               "#DB4437", "#4285F4", "#0F9D58", "#F4B400"]


@register.simple_tag
def logo(text, css_class="logo"):
    letters = format_html_join("", '<span style="color:{}">{}</span>',
                               zip(cycle(LOGO_COLORS), text))
    return format_html('<div class="{}">{}</div>', css_class, letters)


@register.filter
def score_class(game):
    return f"score score-{game.score_label}" if game.score_label else "score"
