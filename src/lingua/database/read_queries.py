"""Loads SQL statements from the sql_queries folder by file name."""
from functools import cache
from pathlib import Path

QUERIES_DIR = Path(__file__).with_name("sql_queries")


@cache
def read_query(name):
    return QUERIES_DIR.joinpath(f"{name}.sql").read_text(encoding="utf-8")
