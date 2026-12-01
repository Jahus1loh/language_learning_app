from src.lingua.database.vision import metric_values
from src.lingua.tests.fakes import FakeVision
from src.lingua.vision.window import METRICS


def test_metric_values_follow_column_order():
    means = {name: index for index, name in enumerate(METRICS)}
    assert metric_values(means) == tuple(range(len(METRICS)))


def test_metric_values_are_null_without_a_face():
    assert metric_values(None) == (None,) * len(METRICS)


def test_withdrawing_consent_deletes_the_sessions():
    store = FakeVision()
    store.give_consent(1)
    store.start_session(1)
    store.withdraw_consent(1)
    assert not store.has_consent(1)
    assert store.sessions == {}
