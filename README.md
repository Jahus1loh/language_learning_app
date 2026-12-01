# Lingua

Flask app for adaptive foreign-language learning with fatigue detection
(see *Raport przejściowy*). `src/lingua` is the web app, and `src/behavioral_monitor`
is the camera-based feature extractor (EAR, MAR, blinks, PERCLOS, yawns).

## Setup
    uv sync                                            # installs app + dev tools
    uv sync --extra vision                             # optional: camera monitoring (OpenCV, MediaPipe)
    uv sync --reinstall-package mysql-connector-python # once, after the old mysql packages were removed
    mysql -u root -p -h 127.0.0.1 < src/lingua/database/schema.sql  # create the database and tables (TCP, so the socket path does not matter)

Create a `.env` file in the project root with the secrets:

    SECRET_KEY=<long random string, at least 32 characters>
    DB_PASSWORD=<your MySQL password>

`DB_HOST`, `DB_PORT`, `DB_USER` and `DB_NAME` can also be set in `.env`. Otherwise the
defaults from `src/lingua/config/conf.toml` are used.

## Run
    uv run flask --app src.lingua.run run --debug      # http://127.0.0.1:5000
    uv run pytest                                      # no MySQL needed (in-memory fakes)
    uv run ruff check src/lingua

## Configuration
All non-secret settings live in `src/lingua/config/conf.toml` and are loaded by
`config/settings.py` (`pathlib` + `tomllib`). `config/config.py` turns them into the
Flask `Config`.

## How the course works
The course is a list of **units** (A2 → B1 → B2). Each unit has **Learn** lessons and a
**unit test**. Unit 1 is always open. A unit's test unlocks when all of its lessons are
completed, and passing the test (≥ `pass_threshold`, 80% in `conf.toml`) unlocks the next
unit. Progress is stored in MySQL (`lesson_progress`, `test_attempts`).

## Camera monitoring (stage E2)
Install the extra with `uv sync --extra vision` and re-run `schema.sql` (it adds the
`vision_*` tables). Then use the **Camera** button in the navbar. The first time, the learner
accepts the consent dialog (RODO art. 9, stored in `vision_consents`). After that:

- `vision/camera_thread.py` runs the colleague's `Camera`, `FaceDetector` and `FeatureExtractor`
  (unchanged, from `src/behavioral_monitor`) in a background thread on this computer;
- the first `calibration_seconds` (with at least `calibration_min_frames` face frames) give the
  session baseline (`vision_sessions.baseline_*`);
- every `summary_interval_seconds` one row of averages goes to `vision_metrics`; no video or
  landmarks are stored;
- `static/vision.js` polls `GET /api/vision/status` every `poll_interval_ms` and shows the live
  values next to the baseline (↑ ↓ →, tolerance `arrow_tolerance`).

The camera stops with the off button, on logout, or after `idle_stop_seconds` without polling
(closed tab). One camera per server, so a second learner gets "camera in use". *Profile* →
"Withdraw consent" deletes the consent and every stored camera row. All settings are in
`[vision]` in `conf.toml`.

## Layout
- `app.py`: app factory (`create_app(content_dir=None, overrides=None)`)
- `config/`: `conf.toml`, settings loader, Flask config
- `content.py`: `ContentStore`, the loaded units and lessons
- `course/`: `schema.py` (JSON structure), `loader.py` (reads unit folders),
  `grading.py` (answer checking, the pass rule), `unlocking.py` (what is open),
  `access.py` (Flask helpers, `LockedError`)
- `database/`: MySQL access; SQL lives in `sql_queries/<name>.sql` (`read_query(name)`),
  `progress.py` stores lesson results and test attempts, `vision.py` camera consent/sessions/metrics
- `modules/`: one file per lesson type, listed in `modules.REGISTRY`; `common.py` has shared views
- `routes/`: auth + profile, home (Learn/Test tabs), unit tests, error handlers
- `vision/`: stage E2 adapter around `src/behavioral_monitor`: `window.py` (averages), `calibration.py`,
  `tracker.py` (baseline + minute rows + live snapshot), `camera_thread.py`, `monitor.py` (one camera),
  `session.py`, `store.py`
- `routes/vision.py`: `/api/vision/{status,consent,start,stop}` and `/profile/vision/withdraw`
- `events.py`: `POST /api/events` and `record()` append answer times and scores to `data/events.jsonl`
- `static/`: `api.js` (`postJSON` with CSRF), `item-timer.js` (per-item response times), module scripts
- `tests/`: pytest suite; `tests/fakes.py` replaces the DB repositories

## Content format
    content/units/<nn_slug>/unit.json    {"id", "title", "level", "order", "description"?}
    content/units/<nn_slug>/<lesson>.json
    content/units/<nn_slug>/test.json

Every lesson has `type`, `id` (unique in the whole course), `title`, `order`, plus its items:

| type | items | item keys |
|---|---|---|
| `vocabulary` | `cards` | `id, front, back, example?` |
| `reading` | `questions` | `id, prompt, options, answer` (index); also `text` |
| `grammar` | `items` | `id, sentence` (with `___`), `answer, answers?, hint?`; also `rule, examples?` |
| `quiz` | `questions` | `id, prompt, options, answer` (index) |
| `matching` | `pairs` | `id, left, right` |
| `ordering` | `items` | `id, words, answer, answers?` |
| `translation` | `items` | `id, source, answers` |

`test.json` has `type: "test"`, `id`, `title` and `questions`, each with a `kind`:
`choice` (`prompt, options, answer`), `gap` (`sentence, answer`), `order` (`words, answer`)
or `translate` (`source, answers`). Typed answers ignore case and punctuation; list extra
accepted variants in `answers`. `uv run pytest` checks that every file loads and every
stated answer is accepted.

## Add a lesson type
Create `modules/<name>.py` with `TITLE`, `TYPE`, `BLURB`, `bp` (most types only need
`form_lesson_views(bp, TYPE, "<name>.html")`), add its schema to `SCHEMA` in
`course/schema.py`, and add it to `REGISTRY`.
