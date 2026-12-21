"""Loads analysis/conf.toml (pathlib + tomllib) and turns its paths into absolute ones.
With --sim, [paths] and [participants] come from simulation/conf.toml's [analysis] instead."""
import tomllib
from functools import cache
from pathlib import Path

CONF_PATH = Path(__file__).with_name("conf.toml")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SIM_CONF_PATH = PROJECT_ROOT / "simulation" / "conf.toml"
OVERRIDES = {}  # section name -> section, filled by use_simulation()


@cache
def load_settings(path=CONF_PATH):
    with Path(path).open("rb") as conf_file:
        return tomllib.load(conf_file)


def use_simulation():
    """Analyse the simulated dry run (device SIM, its own folder) instead of the pilot."""
    OVERRIDES.update(load_settings(SIM_CONF_PATH)["analysis"])


def section(name):
    return OVERRIDES.get(name) or load_settings()[name]


def project_path(relative):
    return PROJECT_ROOT / relative
