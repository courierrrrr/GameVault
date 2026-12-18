import shutil
import tempfile
from datetime import date

from django.core.files.uploadedfile import SimpleUploadedFile
from django.template import Context, Template
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import GameFilterForm
from .models import Categories, Game, Platform, Studio

MEDIA_ROOT = tempfile.mkdtemp()

GIF = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04"
       b"\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class GameVaultTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cls.rpg = Categories.objects.create(name="RPG")
        cls.action = Categories.objects.create(name="Action")
        cls.psp = Platform.objects.create(name="PSP", manufacturer="Sony", release_date=date(2004, 12, 12))
        cls.pc = Platform.objects.create(name="PC", manufacturer="Various", release_date=date(1981, 8, 12))
        studio = Studio.objects.create(name="Type-Moon", founded=date(2000, 1, 1),
                                       country="Japan", bio="Visual novels")
        cls.extra = cls.make_game("Fate/Extra", studio, 2010, 64, [cls.rpg], [cls.psp])
        cls.ccc = cls.make_game("Fate/Extra CCC", studio, 2013, None, [cls.rpg], [cls.psp])
        cls.doom = cls.make_game("Doom", studio, 1993, 93, [cls.action], [cls.pc])

    @staticmethod
    def make_game(title, studio, year, score, categories, platforms):
        game = Game.objects.create(
            title=title, studio=studio, release_date=date(year, 1, 1), description=f"About {title}",
            metacritic_score=score, cover_image=SimpleUploadedFile(f"{year}.gif", GIF, "image/gif"))
        game.categories.set(categories)
        game.platform.set(platforms)
        return game

    def titles(self, response):
        return [g.title for g in response.context["games"]]

    def test_pages_load(self):
        for url in [reverse("home"), reverse("about"), reverse("game_list"),
                    self.extra.get_absolute_url()]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_missing_game_is_404(self):
        self.assertEqual(self.client.get(reverse("game_detail", args=[9999])).status_code, 404)

    def test_list_is_alphabetical_by_default(self):
        response = self.client.get(reverse("game_list"))
        self.assertEqual(self.titles(response), ["Doom", "Fate/Extra", "Fate/Extra CCC"])
        self.assertEqual(response.context["summary"], "3 games")

    def test_search_is_case_insensitive(self):
        response = self.client.get(reverse("game_list"), {"search": "  fate "})
        self.assertEqual(self.titles(response), ["Fate/Extra", "Fate/Extra CCC"])
        self.assertIn('matching "fate"', response.context["summary"])

    def test_filter_by_category_and_platform(self):
        response = self.client.get(reverse("game_list"), {"category": self.action.pk})
        self.assertEqual(self.titles(response), ["Doom"])
        response = self.client.get(reverse("game_list"), {"platform": self.psp.pk})
        self.assertEqual(self.titles(response), ["Fate/Extra", "Fate/Extra CCC"])

    def test_sorting(self):
        expected = {
            "title_desc": ["Fate/Extra CCC", "Fate/Extra", "Doom"],
            "release_date_asc": ["Doom", "Fate/Extra", "Fate/Extra CCC"],
            "release_date_desc": ["Fate/Extra CCC", "Fate/Extra", "Doom"],
        }
        for sort, titles in expected.items():
            with self.subTest(sort=sort):
                response = self.client.get(reverse("game_list"), {"sort": sort})
                self.assertEqual(self.titles(response), titles)

    def test_bad_query_values_are_ignored(self):
        response = self.client.get(reverse("game_list"), {"sort": "nonsense", "category": "abc"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["games"]), 3)

    def test_no_results_message(self):
        response = self.client.get(reverse("game_list"), {"search": "zelda"})
        self.assertContains(response, "No games found.")
        self.assertEqual(response.context["summary"], '0 games matching "zelda"')

    def test_detail_rows_and_related_games(self):
        response = self.client.get(self.extra.get_absolute_url())
        rows = dict(response.context["rows"])
        self.assertEqual(rows["Platforms"], "PSP")
        self.assertEqual(rows["Metacritic"], "64 (mixed)")
        self.assertNotIn("Your rating", rows)
        self.assertEqual([g.title for g in response.context["related"]], ["Fate/Extra CCC"])

    def test_score_label(self):
        self.assertEqual(self.doom.score_label, "favorable")
        self.assertEqual(self.extra.score_label, "mixed")
        self.assertEqual(self.ccc.score_label, "")

    def test_filter_form_lists_sort_options(self):
        choices = dict(GameFilterForm().fields["sort"].choices)
        self.assertEqual(choices["rating_desc"], "Rating (High → Low)")

    def test_logo_tag_colours_each_letter(self):
        html = Template('{% load gamevault_tags %}{% logo "Hi" %}').render(Context())
        self.assertEqual(html.count("<span"), 2)
        self.assertIn('style="color:#4285F4">H</span>', html)
