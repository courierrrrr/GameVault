from django import forms

from .models import Categories, Platform


class GameFilterForm(forms.Form):
    SORT_OPTIONS = {
        "title_asc": ("Title (A–Z)", "title"),
        "title_desc": ("Title (Z–A)", "-title"),
        "rating_desc": ("Rating (High → Low)", "-metacritic_score"),
        "rating_asc": ("Rating (Low → High)", "metacritic_score"),
        "release_date_desc": ("Release date (New → Old)", "-release_date"),
        "release_date_asc": ("Release date (Old → New)", "release_date"),
    }

    search = forms.CharField(required=False, widget=forms.TextInput(
        attrs={"placeholder": "Search games...", "class": "search-input", "type": "search"}))
    category = forms.ModelChoiceField(queryset=Categories.objects.all(), required=False,
                                      empty_label="All categories")
    platform = forms.ModelChoiceField(queryset=Platform.objects.all(), required=False,
                                      empty_label="All platforms")
    sort = forms.ChoiceField(required=False, choices=[("", "Sort by...")] + [
        (key, label) for key, (label, _) in SORT_OPTIONS.items()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("category", "platform", "sort"):
            self.fields[name].widget.attrs.update({"class": "filter-select",
                                                   "onchange": "this.form.submit()"})

    def filter(self, games):
        if not self.is_valid():
            return games
        data = self.cleaned_data
        if data["search"]:
            games = games.filter(title__icontains=data["search"].strip())
        if data["category"]:
            games = games.filter(categories=data["category"])
        if data["platform"]:
            games = games.filter(platform=data["platform"])
        if data["sort"]:
            games = games.order_by(self.SORT_OPTIONS[data["sort"]][1])
        return games.distinct()

    def active_filters(self):
        if not self.is_valid():
            return []
        labels = []
        if self.cleaned_data["search"]:
            labels.append(f'"{self.cleaned_data["search"]}"')
        for name in ("category", "platform"):
            if self.cleaned_data[name]:
                labels.append(str(self.cleaned_data[name]))
        return labels
