"""uv run python -m analysis [--sim] -> tables and figures in [paths] output_dir.
--sim analyses the simulated dry run (simulation/conf.toml [analysis]) instead of the pilot."""
import sys

from analysis.load import load_study
from analysis.settings import use_simulation

USAGE = "Usage: uv run python -m analysis [--sim]"
SIM_MSG = "SIMULATED dry run (device SIM): a functional test, not participant data."
NO_SURVEY_MSG = "survey.csv not found: questionnaire columns and figures are skipped."


def describe(study):
    for name, table in study.tables.items():
        participants = table["participant"].nunique() if not table.empty else 0
        print(f"{name}: {len(table)} rows, {participants} participants")
    if study.survey is None:
        print(NO_SURVEY_MSG)


def main(arguments):
    if arguments not in ([], ["--sim"]):
        raise SystemExit(USAGE)
    if arguments:
        use_simulation()
        print(SIM_MSG)
    describe(load_study())


if __name__ == "__main__":
    main(sys.argv[1:])
