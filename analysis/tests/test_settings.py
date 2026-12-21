import pytest

from analysis import settings
from analysis.__main__ import main


def test_sim_switch_reads_the_simulation_folder_and_device(monkeypatch):
    monkeypatch.setattr(settings, "OVERRIDES", {})
    settings.use_simulation()
    assert settings.section("participants")["devices"] == ["SIM"]
    assert settings.section("paths")["export_dir"].endswith("/sim/export")


def test_without_the_switch_the_pilot_settings_are_used(monkeypatch):
    monkeypatch.setattr(settings, "OVERRIDES", {})
    assert "SIM" not in settings.section("participants")["devices"]


def test_unknown_arguments_are_refused():
    with pytest.raises(SystemExit):
        main(["--simulated"])
