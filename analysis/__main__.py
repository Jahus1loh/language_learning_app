"""uv run python -m analysis [--sim] -> tables and figures in [paths] output_dir.
--sim analyses the simulated dry run (simulation/conf.toml [analysis]) instead of the pilot."""
import sys

from analysis.figures import figure_files
from analysis.load import load_study
from analysis.settings import project_path, section, use_simulation
from analysis.tables import session_rows, tab1, tab2, tab3, tab4

USAGE = "Usage: uv run python -m analysis [--sim]"
SIM_MSG = "SIMULATED dry run (device SIM): a functional test, not participant data."
NO_SURVEY_MSG = "survey.csv not found: questionnaire columns and figures are skipped."


def describe(study):
    for name, table in study.tables.items():
        participants = table["participant"].nunique() if not table.empty else 0
        print(f"{name}: {len(table)} rows, {participants} participants")
    if study.survey is None:
        print(NO_SURVEY_MSG)


def output_folder():
    folder = project_path(section("paths")["output_dir"])
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def unmatched(rows, study):
    """Coded sessions without a questionnaire row (e.g. an accidental second login)."""
    if study.survey is None:
        return []
    missing = rows[rows["code"].notna() & rows["kss_pre"].isna()]
    return [f"{code} session {session}" for code, session in zip(missing["code"], missing["session"])]


def write_tables(study, settings, folder):
    rows = session_rows(study, settings)
    tables = {"tab1_sesje": tab1(rows), "tab2_kamera": tab2(rows),
              "tab3_mrugniecia": tab3(rows), "tab4_testy": tab4(rows, study, settings)}
    for name, table in tables.items():
        table.to_csv(folder / f"{name}.csv", index=False)
    return rows


def write_figures(rows, events, figures, folder):
    for name, figure in figure_files(rows, events, figures).items():
        figure.savefig(folder / name, dpi=figures["dpi"])


def analyse(study):
    settings, folder = {name: section(name) for name in ("camera", "figures")}, output_folder()
    rows = write_tables(study, settings, folder)
    write_figures(rows, study.tables["events"], settings["figures"], folder)
    for session in unmatched(rows, study):
        print(f"No questionnaire row for {session}: check survey.csv (session numbers).")
    print(f"Tables and figures written to {folder}")


def main(arguments):
    if arguments not in ([], ["--sim"]):
        raise SystemExit(USAGE)
    if arguments:
        use_simulation()
        print(SIM_MSG)
    study = load_study()
    describe(study)
    analyse(study)


if __name__ == "__main__":
    main(sys.argv[1:])
