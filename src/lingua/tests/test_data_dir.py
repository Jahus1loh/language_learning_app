from src.lingua.config.config import APP, Config, data_dir


def test_data_dir_comes_from_conf_by_default(monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    assert data_dir(Config.ROOT) == Config.ROOT / APP["data_dir"]


def test_data_dir_from_env_is_relative_to_the_project_root(monkeypatch):
    monkeypatch.setenv("DATA_DIR", "src/lingua/data/sim")
    assert data_dir(Config.ROOT) == Config.ROOT / "data" / "sim"
