from django.db import models
from django.urls import reverse


class Categories(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Studio(models.Model):
    name = models.CharField(max_length=100)
    founded = models.DateField()
    country = models.CharField(max_length=200)
    bio = models.TextField()
    logo = models.ImageField(upload_to='studio_logos/', null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Platform(models.Model):
    name = models.CharField(max_length=100)
    manufacturer = models.CharField(max_length=100)
    release_date = models.DateField()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Game(models.Model):
    STAR_CHOICES = [(n, '⭐' * n) for n in range(1, 6)]

    title = models.CharField(max_length=200)
    categories = models.ManyToManyField(Categories, blank=True)
    studio = models.ForeignKey(Studio, on_delete=models.CASCADE)
    platform = models.ManyToManyField(Platform, blank=True)
    release_date = models.DateField()
    description = models.TextField()
    cover_image = models.ImageField(upload_to='game_covers/')
    metacritic_score = models.IntegerField(null=True, blank=True)
    metacritic_url = models.URLField(null=True, blank=True)
    user_rating = models.IntegerField(choices=STAR_CHOICES, null=True, blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('game_detail', args=[self.pk])

    @property
    def platform_names(self):
        return ", ".join(p.name for p in self.platform.all())

    @property
    def category_names(self):
        return ", ".join(c.name for c in self.categories.all())

    @property
    def score_label(self):
        score = self.metacritic_score
        if score is None:
            return ""
        if score >= 75:
            return "favorable"
        if score >= 50:
            return "mixed"
        return "unfavorable"

    def detail_rows(self):
        rows = [
            ("Studio", self.studio.name),
            ("Platforms", self.platform_names),
            ("Categories", self.category_names),
            ("Release date", self.release_date.strftime("%d %B %Y") if self.release_date else ""),
            ("Metacritic", f"{self.metacritic_score} ({self.score_label})"
                if self.metacritic_score is not None else ""),
            ("Your rating", self.get_user_rating_display() if self.user_rating else ""),
        ]
        return [(label, value) for label, value in rows if value]
