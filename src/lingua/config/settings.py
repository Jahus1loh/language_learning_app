"""Loads the non-secret settings from conf.toml next to this file."""
import tomllib
from functools import cache
from pathlib import Path

CONF_PATH = Path(__file__).with_name("conf.toml")


@cache
def load_settings(path=CONF_PATH):
    with Path(path).open("rb") as conf_file:
        return tomllib.load(conf_file)


def section(name):
    return load_settings()[name]
