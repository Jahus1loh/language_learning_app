from src.lingua.config.config import APP, Config, data_dir


def test_data_dir_comes_from_conf_by_default(monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    assert data_dir(Config.ROOT) == Config.ROOT / APP["data_dir"]


def test_data_dir_from_env_is_relative_to_the_project_root(monkeypatch):
    monkeypatch.setenv("DATA_DIR", "src/lingua/data/sim")
    assert data_dir(Config.ROOT) == Config.ROOT / "data" / "sim"


def test_events_folder_is_created_with_missing_parents(app, client, accounts, tmp_path):
    app.config["DATA_DIR"] = tmp_path / "data" / "sim"
    accounts.create_account("tester", "tester@example.com", "password123")
    client.post("/", data={"username": "tester", "password": "password123"})
    assert (tmp_path / "data" / "sim" / "events.jsonl").exists()
