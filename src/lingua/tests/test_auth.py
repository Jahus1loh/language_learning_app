VALID_USER = {"username": "anna", "email": "anna@example.com", "password": "secret123"}


def register(client, **changes):
    return client.post("/register", data={**VALID_USER, **changes})


def login(client, password=VALID_USER["password"]):
    return client.post("/", data={"username": VALID_USER["username"], "password": password})


def test_register_login_profile_logout(client):
    assert register(client).location == "/"
    assert login(client).location == "/home"
    assert b"anna@example.com" in client.get("/profile").data
    client.post("/logout")
    assert client.get("/profile").location == "/"


def test_wrong_password_is_rejected(client):
    register(client)
    response = login(client, password="wrong-password")
    assert b"Incorrect username or password" in response.data


def test_duplicate_account_is_rejected(client):
    register(client)
    response = register(client, email="other@example.com")
    assert b"already exists" in response.data


def test_invalid_username_is_rejected(client):
    response = register(client, username="a!")
    assert b"3 to 20 letters" in response.data


def test_logged_in_user_skips_login_page(logged_in_client):
    assert logged_in_client.get("/").location == "/home"


def test_profile_shows_course_progress(logged_in_client, progress):
    progress.save_lesson_result(1, "food-a2", 6, 6)
    progress.save_test_attempt(1, "a2-everyday-life", 6, 10, False)
    page = logged_in_client.get("/profile").data.decode()
    assert "1 / 15" in page and "0 / 3" in page and "6/10" in page
