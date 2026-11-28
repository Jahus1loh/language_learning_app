# Lingua

Flask app for adaptive foreign-language learning with fatigue detection
(see *Raport przejściowy*). `src/lingua` is the web app, and `src/behavioral_monitor`
is the camera-based feature extractor (EAR, MAR, blinks, PERCLOS, yawns).

## Setup
    uv sync                                            # installs app + dev tools
    uv sync --reinstall-package mysql-connector-python # once, after the old mysql packages were removed
    mysql -u root -p < src/lingua/database/schema.sql  # create the database and tables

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

## Layout
- `app.py`: app factory (`create_app(content_dir=None, overrides=None)`)
- `config/`: `conf.toml`, settings loader, Flask config
- `content.py`: loads and validates lesson JSON from `content/`; bad files are skipped and listed on the home page
- `database/`: MySQL access; SQL lives in `sql_queries/<name>.sql` and is loaded with `read_query(name)`
- `routes/`: auth (login, register, profile, logout), main pages, error handlers
- `modules/`: one file per learning module (blueprint + `TITLE`, `TYPE`, `BLURB`), listed in `modules.REGISTRY`
- `events.py`: `POST /api/events` and `record()` append answer times and scores to `data/events.jsonl` (input for the fatigue model)
- `static/api.js`: `postJSON(url, body)` sends JSON with the CSRF token
- `tests/`: pytest suite; `tests/fakes.py` replaces the DB repositories

## JSON lesson format
Vocabulary: `{"type":"vocabulary","id":"...","title":"...","level":"A2","cards":[{"id","front","back","example"?}]}`
Reading: `{"type":"reading","id":"...","title":"...","level":"B1","text":"paragraphs separated by a blank line","questions":[{"id","prompt","options":[...],"answer":<index of correct option>}]}`

## Add a module
Create `modules/<name>.py` with `TITLE`, `TYPE`, `BLURB`, `bp`, add its item schema to
`SCHEMA` in `content.py`, then add it to `REGISTRY`.
