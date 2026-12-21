"""uv run python -m analysis -> tables and figures in [paths] output_dir."""
from analysis.load import load_study

NO_SURVEY_MSG = "survey.csv not found: questionnaire columns and figures are skipped."


def describe(study):
    for name, table in study.tables.items():
        participants = table["participant"].nunique() if not table.empty else 0
        print(f"{name}: {len(table)} rows, {participants} participants")
    if study.survey is None:
        print(NO_SURVEY_MSG)


def main():
    describe(load_study())


if __name__ == "__main__":
    main()
