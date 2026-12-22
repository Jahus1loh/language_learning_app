# Lingua

Flask app for adaptive foreign-language learning with fatigue detection
(see *Raport przejściowy*). `src/lingua` is the web app, and `src/behavioral_monitor`
is the camera-based feature extractor (EAR, MAR, blinks, PERCLOS, yawns).

## Setup
    uv sync                                            # installs app + dev tools
    uv sync --extra vision                             # optional: camera monitoring (OpenCV, MediaPipe)
    uv sync --reinstall-package mysql-connector-python # once, after the old mysql packages were removed
    mysql -u root -p -h 127.0.0.1 < src/lingua/database/schema.sql  # create the database and tables (TCP, so the socket path does not matter)

On Windows PowerShell `<` does not work and `mysql` is usually not on the PATH, so run
the schema like this (or open the file in MySQL Workbench and press Execute):

    & "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p -h 127.0.0.1 -e "source src/lingua/database/schema.sql"

Re-running `schema.sql` is safe: it only creates tables that do not exist yet.

Create a `.env` file in the project root with the secrets:

    SECRET_KEY=<long random string, at least 32 characters>
    DB_PASSWORD=<your MySQL password>
    DEVICE_ID=A                 # pilot study: a different letter on every laptop (see below)

`DB_HOST`, `DB_PORT`, `DB_USER` and `DB_NAME` can also be set in `.env`. Otherwise the
defaults from `src/lingua/config/conf.toml` are used.

## Run
    uv run flask --app src.lingua.run run --debug      # http://127.0.0.1:5000
    uv run --extra vision --extra analysis pytest      # no MySQL needed (in-memory fakes)
    uv run ruff check src/lingua analysis simulation

## Configuration
All non-secret settings live in `src/lingua/config/conf.toml` and are loaded by
`config/settings.py` (`pathlib` + `tomllib`). `config/config.py` turns them into the
Flask `Config`.

## How the course works
The course is a list of **units** (A2 → B1 → B2). Each unit has **Learn** lessons and a
**unit test**. Unit 1 is always open. A unit's test unlocks when all of its lessons are
completed, and passing the test (≥ `pass_threshold`, 80% in `conf.toml`) unlocks the next
unit. Progress is stored in MySQL (`lesson_progress`, `test_attempts`).

**First login.** `/survey` asks which level the learner wants to study (the levels come from
the units' `level` field, their names from `[survey.level_names]`; "I'm not sure" starts at
the first level). Units up to the chosen level open at once, higher ones still need the
previous test. Home marks the unit to start from ("Start here" / "Continue here"), and the
level can be changed on *Profile* (a lower level locks higher units again; progress is kept).
The level is stored in `learner_levels`.

**Every login.** The learner rates their sleepiness on the Karolinska Sleepiness Scale
(1–9, standard labels in `[survey.sleepiness_labels]`); on the first login it is on the survey
page. Home sends the learner to whichever of the two questions is still missing.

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

## Fatigue adaptation (stage E3)
Two scores from 0 (fresh) to 1 (tired) are combined into one fatigue level:

- **Camera** (`fatigue/vision_score.py`): how far each finished camera window moved from the
  session baseline (PERCLOS, blinks, yawns, EAR; `[fatigue.vision.*]`).
- **Behaviour** (`fatigue/behaviour_score.py`, `[fatigue.behaviour]`): slower answers (the
  last `recent_answers` of an activity against all earlier ones), fewer correct answers
  (last `accuracy_samples` against all earlier ones) and idle pauses (between
  `idle_gap_seconds` and `away_seconds`, in the last `idle_window_seconds`). While pauses are
  the only signal they count at most `idle_only_cap`, so they alone never reach *high*.
  Answer times leave breaks out: when a break closes or the learner comes back from
  "Still there?", the page sends `learning:resumed` and `flashcards.js` / `item-timer.js`
  start timing again (otherwise the first answer after a 40 s exercise looked 40 s slow and
  led straight to the break menu; found in the simulated dry run).
- **Fusion** (`fatigue/assessment.py`): camera 0.6 / behaviour 0.4 (`[fatigue.fusion.weights]`),
  one alone if the other is missing. Level *low* < 0.35 ≤ *medium* < 0.65 ≤ *high*
  (`[fatigue.levels]`).

`static/fatigue.js` polls `GET /api/fatigue/status` and shows the level in the camera panel.
`fatigue/interventions.py` picks the intervention (przerywnik), and `static/interventions.js`
shows it:

| When | What |
|---|---|
| level *medium* | corner card: a short eye or breathing exercise (the learner picks) |
| level *high* | break dialog: rest, desk workout or a funny video (opens on YouTube), plus a lighter option (review the last finished deck); Home's Test tab says "better take the test later" |
| no answer for `away_seconds` | welcome-back card with a short flashcard warm-up |

After an intervention there is a `cooldown_seconds` pause before the next one (a higher
level may break it); the welcome-back card ignores the cooldown. Interventions are never
shown during unit tests. Exercises and videos are in `content/interventions/*.json`.
Every step is logged (`intervention_shown/accepted/dismissed/finished`).

## Pilot study
Each participant learns for about 8 minutes, so the timings in `conf.toml` are short
(60 s calibration, camera rows every 15 s, 2 min cooldown). The study runs on two
laptops, each with its own MySQL database. Account ids restart at 1 on every laptop, so
every logged row carries `device` (`DEVICE_ID` from `.env`): a participant is
**`device` + `account_id`**.

### What is recorded
Every line of `src/lingua/data/events.jsonl` has `device`, `account_id`, `session_id`
(one per login), `t` (Unix seconds) and `kind`:

| kind | extra fields | when |
|---|---|---|
| `session_started`, `session_ended` | | login, logout |
| `level_chosen` | `level, unsure, source` (survey / profile) | survey, Profile |
| `sleepiness_rated` | `rating` (1–9), `moment` | every login |
| `item_answered` | `lesson, activity, item, ms` | each lesson item |
| `card_answered` | `deck, card, known, ms` | each flashcard |
| `lesson_completed` | `lesson, score, total` | lesson checked |
| `test_submitted` | `unit, score, total, passed` | unit test checked |
| `fatigue_sample` | `level, score, camera, behaviour` | every 10 s (`[fatigue.log]`) |
| `fatigue_level_changed` | `from, to` | level changes |
| `intervention_shown/accepted/dismissed/finished` | `type, choice, level, score` | each intervention step |
| `activity_summary` | `mouse_px, clicks, keys, scrolls, touches, seconds, page, visible` | every 15 s and on leaving a page (counts only, never keys or positions) |
| `inactivity_started` | `nudge_shown, page` | 60 s without mouse, keys, scroll or touch |
| `inactivity_ended` | `seconds, back_by, nudge_shown, page` | first activity afterwards |

The camera writes one row of averages to MySQL `vision_metrics` every 15 s. Study-only
kinds (samples, activity, inactivity, survey answers) are written with `log_only()`, so
they never change the fatigue score.

### Setting up a laptop (once on each)
1. `git pull`, then `uv sync --extra vision`.
2. In `.env` set `SECRET_KEY`, `DB_PASSWORD` and **`DEVICE_ID`**: `A` on the colleague's
   laptop (codes `P01A`…), `M` on the Mac (codes `P01M`…). Without it events say `local`.
3. Run `schema.sql` (see *Setup*; the PowerShell line on Windows).
4. `uv run --extra vision pytest` should pass with nothing skipped.
5. Start the app, register a test account and check that the camera, the survey and the
   "Still there?" card work.

### Before the first participant
- Move the development log aside, so the pilot log starts empty, e.g. in PowerShell:
  `Rename-Item src\lingua\data\events.jsonl events_dev.jsonl`.
- Development accounts stay in MySQL and appear in the export. Write down the highest
  `account_id` (or the date) and filter it out in the analysis.
- Give every participant a **new account**, turn the camera on, and **log out** at the end
  (that writes `session_ended`).
- The experimenter registers each account: login = participant code (`P01A`), email = a
  made-up address (`p01a@pilot.local`), never the participant's own. The consent form
  promises pseudonymised data, so no real name or email may be stored in the app.
- Participants sign the paper consent form (`docs/consent_form.md`, English
  `docs/consent_form_en.md`) before the pre-test sheet.

### Exporting the data
    uv run python -m src.lingua.export

It writes six CSV files to `src/lingua/data/export/<DEVICE_ID>/` (inside `data/`, so never
committed), overwriting the previous export. If MySQL is off, only `events.csv` is written.

| File | One row per | Key columns |
|---|---|---|
| `events.csv` | event | `device, account_id, session_id, t, time_utc, kind` + the fields above |
| `vision_metrics.csv` | 15 s camera window | `device, session_id, account_id, camera_session_id, t, time_utc`, EAR, MAR, blinks, PERCLOS, yawns, face coverage |
| `camera_sessions.csv` | camera start→stop | `device, session_id, camera_session_id, account_id, started_t, ended_t`, baselines |
| `participants.csv` | account | `device, account_id, code, registered_t, level, level_chosen_t` (`code` = the login only if it is a participant code such as `P01A`, else empty; no email) |
| `lesson_progress.csv` | completed lesson | `device, session_id, account_id, lesson_id, best_score, total, completed_t` (first completion) |
| `test_attempts.csv` | test attempt | `device, session_id, attempt_id, account_id, unit_id, score, total, passed, taken_t` |

All times are Unix seconds and match `events.jsonl`. Every file except `participants.csv`
has the `session_id` of the login the row happened in (matched by its time), so a
participant is `device + account_id` and one of their sessions adds `session_id`. To combine both laptops, copy the `A` and `B`
folders into one place and stack the files (their columns may differ slightly, so use a
binding function that fills gaps):

    # R
    library(dplyr)
    events <- bind_rows(read.csv("export/A/events.csv"), read.csv("export/B/events.csv"))
    events$participant <- paste(events$device, events$account_id, sep = "-")

    # Python
    import pandas as pd
    events = pd.concat([pd.read_csv(f"export/{d}/events.csv") for d in "AB"])
    events["participant"] = events["device"] + "-" + events["account_id"].astype(str)

## Simulated dry run
Scripted learners use the running app like a browser, to test logging, export and analysis
before real participants. It is a **functional test, never participant data**: everything goes
to its own MySQL database (`lingua_sim`), its own folder (`src/lingua/data/sim/`) and device
`SIM`, with logins `S01`, `S02`, … (settings in `simulation/conf.toml`).

    uv run python -m simulation setup    # create the lingua_sim database (safe to re-run)
    uv run python -m simulation reset    # delete all SIM data (lingua_sim + data/sim), set up again
    uv run python -m simulation run      # every scripted learner, in real time (session_seconds)
    uv run python -m simulation run 60   # a quick 60-second check
    uv run python -m simulation survey   # made-up questionnaire rows to src/lingua/data/sim/survey.csv
    uv run python -m simulation server   # the app on port 5001 with the SIM settings
    uv run python -m simulation export   # CSV files to src/lingua/data/sim/export/SIM/
    uv run python -m analysis --sim      # analyse the dry run (output in src/lingua/data/sim/analysis/)

A full dry run is `reset`, `run`, `survey`, `export`, then `analysis --sim`. The questionnaire
answers are set per learner in `simulation/conf.toml` (`[survey]`, `[learners.survey]`) to fit
each learner's behaviour, and every row says `SIMULATED, not a real participant` in `comments`.
`--sim` takes `[paths]` and `[participants]` from `simulation/conf.toml` `[analysis]`, so the
dry run is never mixed with the pilot.

`reset` only drops a database whose name ends in `_sim` (never the real one) and only deletes
a folder whose name ends in `sim` inside `src/lingua/data/`. Run it before each dry run, so
earlier test runs do not mix with it. The learners (`[[learners]]` in `simulation/conf.toml`)
send the same requests and events as the pages' JavaScript, but have no camera: the camera
score stays empty, so a dry run tests the behaviour score, logging, export and analysis only.

The app reads `DATA_DIR` from the environment (relative to the project root) before
`[app] data_dir`, which is how the simulation keeps its events apart.

## Analysis of the pilot data
    uv sync --extra analysis           # pandas + matplotlib
    uv run python -m analysis          # reads the exports, writes tables/figures
    uv run python -m analysis --sim    # the same for the simulated dry run (see above)

Settings are in `analysis/conf.toml`:

- `[paths]`: the export folder (one subfolder per device, as written by
  `python -m src.lingua.export`), `survey_file` and `output_dir` (both inside the git-ignored
  `src/lingua/data/`).
- `[participants] devices`: the export folders read (`A`, `M`). Every row is named after its
  folder, so rows logged before a laptop's `DEVICE_ID` changed still belong to that laptop.
- `[participants] last_dev_account`: the highest development account id on each laptop.
  Those accounts, and every event logged before `device`/`session_id` existed, are left out.
  **Set it before analysing pilot data.**
- `[[participants.adopted]]`: a development account whose learning counts as a participant's
  sessions. Its rows from `since` on get the given code; earlier rows stay out. Used once:
  on 21.12.2026 P01M's first session was run on the Mac's account 4, so it is cut to the
  learning (22:14:31–22:23:27). P01M's later sessions log in to the same account.

Questionnaire answers (paper sheets: `docs/questionnaire.md` in Polish, `docs/questionnaire_en.md`
in English, same question numbers) are typed into `survey.csv` with the header of
`analysis/survey_template.csv`, coded as described in `docs/survey_codebook.md`. Until that file exists the questionnaire parts are skipped.
Participants are linked by code: a login such as `P01A` is exported as `code` in
`participants.csv` (pattern `participant_code_pattern` in `[study]`), other logins never are.

`analysis/load.py` combines both devices into one table per file, keeps only pilot rows and adds
`participant` (`device-account_id`, e.g. `A-7`) and `t_rel` (seconds since the session started).

## Project status and next steps
Done (all on `main`):

- Stages E1–E3: course, camera monitoring, fatigue score and interventions.
- Pilot study: first-login level survey, KSS at every login, `device` + `session_id` on every
  event, activity log every 15 s, "Still there?" after 60 s, pilot timings (60 s calibration,
  8 min of learning), pause-only fatigue capped at *medium*, CSV export with participant codes.
- Docs: `docs/report_template.md` (8-page report outline in Polish: research questions P1–P4,
  procedure, data preparation, which tables and figures to make from which columns) and
  `docs/questionnaire.md` (participant questionnaire: before / after with NASA-TLX / control).
- Analysis steps a–c: loading; *Tab. 1–4* (one row per session: sessions, camera quality,
  blink check, exploratory Wilcoxon/Spearman tests) and *Rys. 2–7* as CSV/PNG in `output_dir`.
- Simulated dry run (`simulation/`), which found and fixed two scoring issues before the pilot.

Next:

Steps 1 and 2 below are done (kept for reference); the pilot runs on 21–22.12.2026 with the
app frozen (no personal PERCLOS threshold or head tilt yet). The report draft is in the
git-ignored `src/lingua/data/raport/`.

1. **Analysis step b, tables** (`docs/report_template.md`, section D): *Tab. 1* one row per
   participant (code, device, questionnaire background, KSS and fatigue before/after, RTLX,
   answers, % correct, interventions shown/accepted, mean fatigue score) and *Tab. 2* camera
   quality (median FPS, median face coverage, % windows excluded). Write them as CSV to
   `output_dir`. Real FPS = `frames / face_coverage / window_seconds`, because `frames` counts
   only frames with a face; exclude windows with `face_coverage < 0.5` or FPS < 15
   (thresholds go into `analysis/conf.toml`).
2. **Analysis step c, figures** (PNG to `output_dir`): Rys. 2 one participant's timeline
   (`fatigue_sample` score/camera/behaviour over `t_rel`, dashed threshold lines at 0.35/0.65,
   intervention markers, inactive periods shaded), Rys. 3 before→after KSS and fatigue 1–10,
   Rys. 4 app fatigue score vs subjective rating, Rys. 5 every participant's score over
   normalised time with the median, Rys. 6 intervention outcomes per type. One y-axis per chart,
   thin 2 px lines, categorical colours in a fixed order (`#257de0`, `#f47230`, `#00b894`),
   threshold lines dashed in grey `#666666`.
3. **Run the pilot** on both laptops (*Pilot study* above), type the questionnaires into
   `survey.csv`, set `last_dev_account`, export, run the analysis.
4. **Write the report** from `docs/report_template.md`.

### How we work on this project
- Small steps: implement one part, show it, get it approved, then commit and push to `main`.
  Any design decision is asked about (with suggestions), never guessed.
- Functions about 5 lines, 10 at most; clear names; small modules.
- Tunable values go into `conf.toml` (app: `src/lingua/config/conf.toml`, analysis:
  `analysis/conf.toml`), loaded with `pathlib` + `tomllib`.
- Every change comes with tests; run `uv run --extra vision --extra analysis pytest` and
  `uv run ruff check src/lingua analysis simulation`. Check app changes in the running app too.
- Commit messages describe the change in plain words; no AI co-author lines.
- Things that are easy to get wrong:
  - Events that must not change the fatigue score (study data) are written with
    `events.log_only()` or listed in `UNSCORED_KINDS`; `events.record()` feeds the score, and
    an extra event between answers would split the learner's pauses.
  - Scripts must not call `create_app()` against the real database: its start-up closes camera
    sessions that are still running (the export uses its own connection for that reason).
  - Account ids restart at 1 on every laptop: a participant is always `device` + `account_id`.
  - Times in the exports are Unix seconds (`t`, `*_t`) and match between JSON and MySQL.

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
- `routes/`: auth + profile, home (Learn/Test tabs), unit tests, error handlers,
  `survey.py` (first-login level survey, level on Profile), `sleepiness.py` (KSS at login),
  `fatigue.py` (`/api/fatigue/{status,content,intervention}`)
- `survey/`: `levels.py` (levels offered in the survey), `sleepiness.py` (the KSS scale)
- `fatigue/`: stage E3 scores, level, interventions and their content, `level_log.py`
  (fatigue timeline), `learner_state.py` (per-login state in memory)
- `export/`: pilot-study CSV export (`uv run python -m src.lingua.export`)
- In the project root (not in `src/lingua`): `analysis/` (pilot-data analysis: `load.py`,
  `conf.toml`, tests), `simulation/` (simulated dry run) and `docs/` (report template, participant questionnaire and consent form in Polish and English, survey codebook)
- `vision/`: stage E2 adapter around `src/behavioral_monitor`: `window.py` (averages), `calibration.py`,
  `tracker.py` (baseline + minute rows + live snapshot), `camera_thread.py`, `monitor.py` (one camera),
  `session.py`, `store.py`
- `routes/vision.py`: `/api/vision/{status,consent,start,stop}` and `/profile/vision/withdraw`
- `events.py`: `POST /api/events`; `record()` appends an event to `data/events.jsonl` and feeds
  the fatigue score, `log_only()` only appends (study data such as activity and samples)
- `static/`: `api.js` (`postJSON` with CSRF), `item-timer.js` (per-item response times),
  `fatigue.js`, `interventions.js`, `activity.js` (activity counts), `inactivity.js`
  ("Still there?"), module scripts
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
