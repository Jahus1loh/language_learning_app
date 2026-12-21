import mysql.connector

from src.lingua.config.settings import section
from src.lingua.database import vision as vision_db
from src.lingua.routes.vision import init_vision
from src.lingua.vision.monitor import CameraUnavailableError, Monitor


def camera(app):
    return app.extensions["vision_monitor"]


def test_status_is_off_before_starting(logged_in_client):
    body = logged_in_client.get("/api/vision/status").get_json()
    assert body["state"] == "off"
    assert body["consent"] is False


def test_status_needs_login(client):
    assert client.get("/api/vision/status").status_code == 302


def test_start_without_consent_is_refused(logged_in_client):
    assert logged_in_client.post("/api/vision/start").status_code == 403


def test_start_after_consent_runs_the_camera(logged_in_client):
    logged_in_client.post("/api/vision/consent")
    body = logged_in_client.post("/api/vision/start").get_json()
    assert body["state"] == "calibrating"


def test_stop_turns_the_camera_off(app, logged_in_client):
    logged_in_client.post("/api/vision/consent")
    logged_in_client.post("/api/vision/start")
    logged_in_client.post("/api/vision/stop")
    assert not camera(app).owned_by(1)


def test_busy_camera_is_reported(app, logged_in_client):
    camera(app).start(app, account_id=99)
    logged_in_client.post("/api/vision/consent")
    assert logged_in_client.post("/api/vision/start").status_code == 409


def test_logout_stops_the_camera(app, logged_in_client):
    logged_in_client.post("/api/vision/consent")
    logged_in_client.post("/api/vision/start")
    logged_in_client.post("/logout")
    assert not camera(app).owned_by(1)


def test_withdraw_deletes_consent_and_sessions(logged_in_client, vision_store):
    logged_in_client.post("/api/vision/consent")
    vision_store.start_session(1)
    response = logged_in_client.post("/profile/vision/withdraw")
    assert response.status_code == 302
    assert not vision_store.consents and not vision_store.sessions


def no_camera(app, account_id):
    raise CameraUnavailableError("The camera could not be opened.")


def test_missing_camera_is_reported(app, logged_in_client):
    app.extensions["vision_monitor"] = Monitor(no_camera)
    logged_in_client.post("/api/vision/consent")
    response = logged_in_client.post("/api/vision/start")
    assert response.status_code == 503
    assert response.get_json()["error"] == "The camera could not be opened."


def test_pages_show_the_camera_indicator(logged_in_client):
    page = logged_in_client.get("/home").get_data(as_text=True)
    assert 'id="vision"' in page
    assert "Zgoda na monitorowanie kamerą" in page


def test_consent_states_the_configured_window_and_calibration(logged_in_client):
    page = logged_in_client.get("/home").get_data(as_text=True)
    vision = section("vision")
    assert f"co {vision['summary_interval_seconds']} s średnie" in page
    assert f"z pierwszych {vision['calibration_seconds']} s" in page


def test_profile_offers_withdrawal_only_after_consent(logged_in_client):
    assert "Withdraw consent" not in logged_in_client.get("/profile").get_data(as_text=True)
    logged_in_client.post("/api/vision/consent")
    assert "Withdraw consent" in logged_in_client.get("/profile").get_data(as_text=True)


def test_withdrawal_is_confirmed_on_the_profile(logged_in_client):
    logged_in_client.post("/api/vision/consent")
    page = logged_in_client.post("/profile/vision/withdraw", follow_redirects=True)
    assert "Your camera data has been deleted" in page.get_data(as_text=True)


def test_app_start_closes_sessions_left_open(app, vision_store):
    vision_store.start_session(1)
    init_vision(app)
    assert vision_store.sessions[1]["ended"]


def test_app_starts_even_without_the_database(app, monkeypatch):
    def unreachable():
        raise mysql.connector.InterfaceError("no server")
    monkeypatch.setattr(vision_db, "close_open_sessions", unreachable)
    init_vision(app)
    assert "vision_monitor" in app.extensions
