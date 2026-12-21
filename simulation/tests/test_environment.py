import os

import pytest

from simulation import database, environment, folder
from simulation.settings import section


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


@pytest.mark.parametrize("name", ["pythonlogin", "lingua", "sim_lingua"])
def test_only_a_simulation_database_can_be_dropped(name):
    with pytest.raises(SystemExit):
        database.droppable(name)


def test_the_simulation_database_can_be_dropped():
    name = section("environment")["db_name"]
    assert database.droppable(name) == name


@pytest.mark.parametrize("relative", ["src/lingua/data", "src/lingua", "src/lingua/data/export",
                                      "src/lingua/data/../content/sim", "/tmp/sim"])
def test_only_a_sim_folder_inside_data_can_be_deleted(relative):
    with pytest.raises(SystemExit):
        folder.checked_folder(relative)


def test_deleting_the_sim_folder_keeps_the_real_data(monkeypatch, tmp_path):
    data = tmp_path / "src" / "lingua" / "data"
    (data / "sim").mkdir(parents=True)
    (data / "sim" / "events.jsonl").write_text("{}")
    (data / "events.jsonl").write_text("{}")
    monkeypatch.setattr(folder, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(folder, "DATA_ROOT", data)
    folder.remove_data_folder("src/lingua/data/sim")
    assert not (data / "sim").exists() and (data / "events.jsonl").exists()
