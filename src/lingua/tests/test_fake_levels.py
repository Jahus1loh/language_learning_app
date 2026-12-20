from src.lingua.tests.fakes import FakeLevels


def test_no_level_before_the_survey():
    assert FakeLevels().chosen_level(1) is None


def test_choosing_again_replaces_the_level():
    fake = FakeLevels()
    fake.save_level(1, "A2")
    fake.save_level(1, "B2")
    assert fake.chosen_level(1) == "B2"
    assert fake.chosen_level(2) is None
