"""Loads analysis/conf.toml (pathlib + tomllib) and turns its paths into absolute ones."""
import tomllib
from functools import cache
from pathlib import Path

CONF_PATH = Path(__file__).with_name("conf.toml")
PROJECT_ROOT = Path(__file__).resolve().parents[1]


@cache
def load_settings(path=CONF_PATH):
    with Path(path).open("rb") as conf_file:
        return tomllib.load(conf_file)


def section(name):
    return load_settings()[name]


def project_path(relative):
    return PROJECT_ROOT / relative
