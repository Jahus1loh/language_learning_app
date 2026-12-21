from simulation.persona import JITTER, Persona

STEADY = {"code": "T01", "about": "", "level": "A2", "kss": 3, "answer_seconds": 10.0,
          "accuracy": 1.0, "tired_after_seconds": 0, "tired_slowdown": 1.0,
          "tired_accuracy": 1.0, "pauses": [[100, 70], [200, 150]], "breaks": "accept"}
TIRING = {**STEADY, "code": "T02", "tired_after_seconds": 60, "tired_slowdown": 2.0,
          "tired_accuracy": 0.0, "breaks": "dismiss"}


def test_a_learner_tires_only_after_its_time():
    persona = Persona(TIRING)
    assert not persona.tired(59) and persona.tired(60)
    assert not Persona(STEADY).tired(10_000)


def test_tired_answers_are_slower_and_wrong():
    persona = Persona(TIRING)
    assert persona.answer_seconds(61) >= 10.0 * 2.0 * JITTER[0]
    assert persona.answers_correctly(10) and not persona.answers_correctly(61)


def test_the_same_learner_behaves_the_same_on_every_run():
    first, second = Persona(STEADY), Persona(STEADY)
    assert [first.answer_seconds(0) for _ in range(5)] == [second.answer_seconds(0) for _ in range(5)]


def test_pauses_come_due_once_each():
    persona = Persona(STEADY)
    assert persona.pause_due(99, set()) is None
    assert persona.pause_due(150, set()) == (100, 70)
    assert persona.pause_due(250, {100}) == (200, 150)


def test_breaks_and_idle_activity():
    assert Persona(STEADY).accepts_breaks() and not Persona(TIRING).accepts_breaks()
    assert set(Persona(STEADY).activity_counts(idle=True).values()) == {0}
