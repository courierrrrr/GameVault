**GameVault** is a personal video game database web application built with Django. Browse, search, filter, and sort your favourite games — complete with cover art, studio info, platform details, Metacritic scores, and more.

> Created as part of a Master's degree in Applied Informatics at IHU University.

---

## Features

- **Home page** with a clean, minimal landing experience
- **Game catalogue** with a responsive card grid
- **Search** games by title
- **Filter** by category and platform
- **Sort** by title, Metacritic score, or release date (ascending/descending)
- **Hover previews** on game cards showing cover art and a short description
- **Related games** on each detail page, from the same categories
- **Game detail pages** with full info: studio, platforms, release date, description, Metacritic score & link
- **Django Admin** panel with search, filters and cover thumbnails for games, studios, platforms and categories
- **Dark/light theme** support via CSS variables
- Deployed on **PythonAnywhere**

---

## Tech Stack

| Layer     | Technology           |
|-----------|----------------------|
| Backend   | Python 3 / Django 5  |
| Database  | SQLite               |
| Frontend  | Django templates and forms, CSS |
| Media     | Django media file handling |
| Hosting   | PythonAnywhere       |


## Data Models

- **Game** — title, description, cover image, release date, Metacritic score & URL, user rating, linked studio, categories, and platforms
- **Studio** — name, founding date, country, bio, logo
- **Platform** — name, manufacturer, release date
- **Categories** — name

---

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/courierrrrr/GameVault.git
cd GameVault

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Settings: copy the example and set your own secret key
cp .env.example .env

# Apply database migrations
python manage.py migrate

# Create a superuser for the admin panel
python manage.py createsuperuser

# Run the development server
python manage.py runserver

# Run the tests
python manage.py test game
```

## Usage

- Visit `/` for the home page
- Visit `/games/` to browse and search the full game catalogue
- Visit `/games/<id>/` for a game's detail page
- Visit `/admin/` to manage all content via the Django admin panel

---

## License

This project was created for academic purposes. Feel free to use it as a reference or starting point for your own projects.
