import os

import pytest

from simulation import database, environment


def test_simulation_has_its_own_database_device_and_folder():
    variables = environment.simulation_variables()
    assert variables["DEVICE_ID"] == "SIM"
    assert variables["DB_NAME"] != database.DB["name"]
    assert variables["DATA_DIR"].startswith("src/lingua/data/")


def test_environment_is_set_for_the_app(monkeypatch):
    for name in ("DB_NAME", "DEVICE_ID", "DATA_DIR"):
        monkeypatch.delenv(name, raising=False)
    environment.use_simulation_environment()
    assert os.environ["DEVICE_ID"] == "SIM"
    for name in ("DB_NAME", "DEVICE_ID", "DATA_DIR"):
        monkeypatch.delenv(name)


def test_schema_is_rewritten_for_the_simulation_database():
    statements = database.schema_statements("lingua_sim")
    assert "CREATE DATABASE IF NOT EXISTS `lingua_sim`" in statements[0]
    assert not any(f"`{database.DB['name']}`" in statement for statement in statements)


def test_real_database_is_refused():
    with pytest.raises(SystemExit):
        database.schema_statements(database.DB["name"])
