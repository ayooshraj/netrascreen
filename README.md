# NetraScreen

Explainable AI screening for diabetic retinopathy in rural India. A Django web application built for the course INT253 (Web Development in Python using Django).

A health worker registers a patient and uploads a retina (fundus) photo. A pretrained model suggests a grade and shows which parts of the image influenced the score. An eye doctor then confirms or corrects the result.

> **Prototype only.** This is a screening aid built for coursework. It is not a medical device and does not give a diagnosis. A doctor must confirm every referral.

## Features

- Public website with a request-access form (no account is created automatically)
- Role-based access using Django Groups and permissions: health worker, doctor, administrator
- Patient registration with validation and recorded consent
- Fundus photo upload, automatic grading (0 to 4) and an occlusion-sensitivity map
- Doctor review queue
- Session-based village selection and a cookie-based text size preference
- Django admin, custom error pages and automated tests

## Tech stack

| Part | Used |
| --- | --- |
| Backend | Python 3.12, Django 5.2 |
| Database | SQLite |
| Frontend | Django templates, Bootstrap 5, custom CSS and a little JavaScript |
| Model runtime | ONNX Runtime, NumPy, Pillow |

## Setup (macOS or Linux)

Needs Python 3.10 or newer (3.12 was used).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py fetch_model
.venv/bin/python manage.py runserver 8431
```

Then open <http://localhost:8431>.

On Windows, use `py -m venv .venv` and replace `.venv/bin/` with `.venv\Scripts\`.

- `seed_demo` creates the roles, sample villages, sample patients and two demo users. It prints their logins. These are for local demos only.
- `fetch_model` downloads the model files (about 80 MB). Without them the app runs in a clearly labelled demo mode.
- For the admin site, run `python manage.py createsuperuser`, then open `/admin/`.

## Run in VS Code

1. **File > Open Folder** and choose this folder.
2. Press **Cmd+Shift+B** (Windows: Ctrl+Shift+B) to start the server.
3. Open <http://localhost:8431>.

## View the database

The data is stored in `db.sqlite3`, created by `migrate`. It is a binary file, so a text editor cannot show it.

- In VS Code, install the **SQLite Viewer** extension, then click `db.sqlite3`.
- Or use the terminal:

```bash
sqlite3 db.sqlite3 ".tables"
sqlite3 -header -column db.sqlite3 "SELECT id, name, age, village_id FROM patients_patient;"
```

## Tests

```bash
.venv/bin/python manage.py test
```

## Project structure

```text
netra/       settings, root URLs, shared form and test helpers
accounts/    login, logout, registration, roles, preferences
patients/    villages and patient records
screening/   uploads, predictions, doctor review, model code (screening/ml)
pages/       public website, access requests, error pages
templates/   Django templates
static/      CSS, JavaScript, logo and vendored libraries
```

## The model

- Source: [senanurcetin/aptos-retinopathy-grader](https://huggingface.co/senanurcetin/aptos-retinopathy-grader) (MIT licence), a five-model EfficientNet-B0 ensemble. This project did not train it.
- A small local check on 37 APTOS photos: 20 of 21 referable eyes were flagged, 11 of 16 non-referable eyes were correctly not flagged, and the exact grade matched 59% of the time. The sample is small and may overlap the training data.
- The model's own card reports much lower sensitivity on a different dataset (Messidor-2). Results do not transfer automatically to new cameras or populations.
- The map shows what the score is sensitive to. It is weak evidence and does not locate disease reliably.
- "Confidence" in the interface means how many of the five models agree.

## Deployment note

The settings are for local development. Before hosting it anywhere, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` and `DJANGO_ALLOWED_HOSTS`, serve static and media files properly, and do not run `seed_demo`. GitHub Pages cannot run Django.

## Credits

Bootstrap and Bootstrap Icons (MIT), Manrope and Instrument Serif fonts (SIL Open Font License).
