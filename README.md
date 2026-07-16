# Sticky Notes

A Django app for creating, viewing, editing, and deleting sticky notes.
No authentication required — single-user app.

## Setup

```
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt

python manage.py migrate
python manage.py collectstatic
python manage.py runserver
```

Visit http://127.0.0.1:8000/

## Run tests

```
python manage.py test notes
```

## Project structure

- `notes/models.py` — the `Note` model (title, content, created_at, updated_at)
- `notes/forms.py` — `NoteForm`, a ModelForm bound to `Note`
- `notes/views.py` — CRUD views (list, create, update, delete)
- `notes/urls.py` — app URL patterns, included from the project's `urls.py`
- `notes/templates/notes/` — `base.html` plus list, form, and delete-confirm templates
- `notes/static/notes/css/style.css` — sticky-note visual styling on top of Bootstrap 5
- `notes/tests.py` — unit tests for the model and all CRUD views
