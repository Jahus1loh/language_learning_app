"""Small helpers for tables that may lack columns (no questionnaire yet, no test taken)."""


def with_columns(table, names):
    """Missing columns added as empty."""
    missing = [name for name in names if name not in table.columns]
    return table.reindex(columns=[*table.columns, *missing])
