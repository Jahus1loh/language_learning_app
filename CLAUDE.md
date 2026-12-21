# Notes for Claude

Read `README.md` first, especially **Project status and next steps** (what is done, what is
next) and **How we work on this project** (workflow and code conventions). In short:

- Work in small steps: implement one part, show it, ask, and commit + push to `main` only after
  approval. Ask about every design decision (offer suggestions), never guess.
- Functions about 5 lines (10 at most), clear names, tunable values in `conf.toml` loaded with
  `pathlib`.
- Run `uv run --extra vision --extra analysis pytest` and `uv run ruff check src/lingua analysis simulation`
  before proposing a commit.
- No AI co-author lines in commits or pull requests.
- The report outline is `docs/report_template.md` (Polish); the next coding task is analysis
  step b (tables) in `analysis/`.
