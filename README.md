# Kathaa AI

This repository contains the Kathaa AI Django web app and the Flutter mobile client.

## Apps

- **Web app (`/`):** a runnable Django MVP of the classroom with OCR upload, 12-state guided reading, mispronunciation memory, spaced revision, tutor marketplace, heatmaps and 80/20 payouts. The UI follows `design.pdf` and supports Bengali, Hindi and English without requiring external AI keys.
- **Mobile app (`mobile_app/`):** an offline Flutter prototype of the learner and tutor journeys with Android, iOS, and web runners. See [`mobile_app/README.md`](mobile_app/README.md) for details.

### Mobile app quick start

```powershell
cd mobile_app
flutter pub get
flutter run
flutter analyze
flutter test
```

## Web app quick start

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

Demo accounts:

- Student: `riya` / `demo1234`
- Tutor: `mrs.sen` / `demo1234`
- Admin: `admin` / `demo1234`

Seeded demo data includes 30 pilot students, 4 chapters, 30 paid sales (₹4,470 gross, ₹3,576 tutor share, ₹894 platform share), due revision tasks and a word-level struggle heatmap.

## Docker stack

```powershell
docker compose up --build
docker compose exec web python manage.py seed_demo
```

This starts Django, MySQL 8, Redis, MinIO, Celery worker and Celery beat. The default non-Docker settings use SQLite and eager Celery so the app runs locally with no services.

## Product rules implemented

- `classroom/fsm.py`: guarded 12-state flow from `01_UPLOAD` to `12_CH_TEST`.
- `core/services/llm.py`: 3-2-1 recall gate (`3×` read, `2×` blind explain, `1×` summary) before `05_CORRECT`.
- `memory/services.py`: `2-7-30` revision tasks; exam mode adds `1-4-7`.
- `studio/services.py`: green/amber/red struggle thresholds at `<40%`, `40–70%`, `>70%`, with extra drills and Bengali tutor notifications.
- `core/utils.py` and `marketplace/services.py`: every purchase stores an 80% tutor share and 20% platform share.
- `api/`: REST endpoints under `/api/v1/`, JWT auth and Swagger/OpenAPI docs at `/api/v1/docs/`.

## Vendor stubs

No API keys are needed. `OCR`, `STT`, `TTS`, `LLM`, `Vision`, payments and storage are selected in `core/services/registry.py` and default to deterministic `stub` providers. `RAZORPAY_MOCK=1` enables the test purchase flow. Set the real provider + key environment variables in `.env` to swap adapters.

## Tests

```powershell
python -m pytest
npm install
npx playwright install chromium
npm run test:e2e
```

Python tests cover FSM guards, recall gating, `2-7-30` scheduling, 80/20 money split, heatmap thresholds/interventions, purchase-to-unlock and page rendering. Playwright covers student and tutor journeys in Chromium.

## Translations

Source catalogs are in `locale/bn/LC_MESSAGES/django.po` and `locale/hi/LC_MESSAGES/django.po`; compiled `.mo` files are included. To recompile after editing a `.po` file:

```powershell
python -m pip install polib
python -c "import polib; polib.pofile(r'locale\bn\LC_MESSAGES\django.po').save_as_mofile(r'locale\bn\LC_MESSAGES\django.mo'); polib.pofile(r'locale\hi\LC_MESSAGES\django.po').save_as_mofile(r'locale\hi\LC_MESSAGES\django.mo')"
```

## Privacy

Student text/audio stays local in the demo. `POST /privacy/delete-my-data/` deletes the requesting student's sessions, WordEvents, ledger entries, revision tasks and related classroom data.
