# FitForge - Django fitness hub

Web Development Lab project (Experiments 1 to 10). Domain: fitness.

## Run it locally

```bash
python -m venv venv
venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed             # demo categories + 12 exercises
python manage.py createsuperuser  # needed to add/edit/delete exercises (staff only)
python manage.py runserver
```

Open http://127.0.0.1:8000/ . Admin is at /admin/.

## Where each experiment lives

| Exp | Where to look |
|---|---|
| 1 HTML/CSS page | `core/templates/core/home.html`, `core/static/core/css/style.css` |
| 2 JS validation | `core/static/core/js/script.js` (signup checks, password meter) |
| 3 Django project | `fitforge/` (settings, urls) and the `core` app |
| 4 Templates | `base.html`, `{% extends %}`, `{% for %}`, `{% include %}` in `core/templates/core/` |
| 5 CRUD with ORM | `core/models.py`; try it in `python manage.py shell` (below) |
| 6 Authentication | `SignUpForm`, `signup` view, login/logout URLs in `core/urls.py` |
| 7 Image upload | `Profile.avatar`, `core/validators.py`, `profile_edit` view |
| 8 Pagination | `paginate_by` on `ExerciseListView` and `LogListView` |
| 9 Deployment | steps below |
| 10 Final project | whole app: exercise CRUD (staff), workout log CRUD (users), dashboard |

### ORM practice in the shell (Exp 5)

```python
from core.models import Category, Exercise
c = Category.objects.get(name="Strength")
Exercise.objects.create(title="Pull-Up", category=c, level="I", description="Hang, pull your chin over the bar.")  # Create
Exercise.objects.filter(category=c)                                                                            # Read
e = Exercise.objects.get(title="Pull-Up"); e.level = "A"; e.save()                                              # Update
e.delete()                                                                                                     # Delete
```

## Adding videos and images
- In the app (as staff) use **Add exercise**: upload a photo, paste a YouTube link, or upload an mp4/webm.
- Home page hero video: put `hero.mp4` in `core/static/core/videos/`.
- Category and exercise photos can also be set in `/admin/`.

## Deploy on PythonAnywhere (Exp 9)
1. Push the project to GitHub, then on PythonAnywhere open a Bash console: `git clone <your repo>`.
2. `mkvirtualenv fitforge --python=python3.11` then `pip install -r requirements.txt`.
3. Web tab: add a new web app (Manual configuration, same Python version). Set the virtualenv path.
4. In the WSGI file point to the project (`sys.path.append(...)`) and set `DJANGO_SETTINGS_MODULE = 'fitforge.settings'`. Also set environment variables: `SECRET_KEY` (a long random string) and `DEBUG=0`.
5. In the console: `python manage.py migrate`, `python manage.py seed`, `python manage.py collectstatic`, `python manage.py createsuperuser`.
6. Web tab > Static files: map `/static/` to `<project>/staticfiles` and `/media/` to `<project>/media`.
7. Reload the web app.

(Render also works: build command `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`, start command `gunicorn fitforge.wsgi`. Note its free disk is wiped on redeploy, so uploads and SQLite data do not persist.)

## Git workflow (Exp 10)
```bash
git init
git add .
git commit -m "Exp 3: Django project and models"
git branch -M main
git remote add origin https://github.com/<you>/fitforge.git
git push -u origin main
```
Commit once per experiment so your history shows progress.


## Included fitness media

- Generated local fitness photos are in `core/static/core/images/` for the hero and visual styling.
- Category photos are also copied into `media/categories/` and attached to the four categories when you run `python manage.py seed`.
- The seed command attaches category photos to the exercise records and adds four creator-hosted YouTube workout embeds (strength, cardio, yoga and HIIT). The videos stream from YouTube; they are not copied into this project. An internet connection is required to play them.

After extracting the project, run:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. If you have already run the seed command before, run it again so it can fill the missing image and video fields on the existing demo records.
