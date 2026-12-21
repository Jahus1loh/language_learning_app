import pytest

from simulation.learner import LOGGED_IN_MARK, SimulatedLearner
from simulation.persona import Persona
from simulation.settings import section
from simulation.tests.test_persona import STEADY, TIRING

RUN = {"session_seconds": 100, "poll_seconds": 5, "activity_seconds": 15, "tick_seconds": 0.5,
       "password": "pw", "email_domain": "sim.local"}
SETTINGS = {"run": RUN, "breaks": section("breaks"), "inactive_seconds": 60}
DECK = {"id": "deck", "type": "vocabulary", "cards": [{"id": "a"}, {"id": "b"}, {"id": "c"}]}
QUIZ = {"id": "quiz", "type": "quiz", "questions": [
    {"id": "q1", "options": ["x", "y"], "answer": 0}, {"id": "q2", "options": ["x", "y"], "answer": 1}]}
UNIT = {"id": "u1", "lessons": [QUIZ], "test": {"id": "u1-test", "type": "test", "questions": [
    {"id": "t1", "kind": "choice", "options": ["x", "y"], "answer": 0},
    {"id": "t2", "kind": "choice", "options": ["x", "y"], "answer": 1}]}}


class FakeBrowser:
    def __init__(self, statuses=(), logged_in=True, locked=()):
        self.calls, self.pages, self.statuses = [], [], list(statuses)
        self.reply = LOGGED_IN_MARK if logged_in else "<form>login</form>"
        self.locked, self.url = set(locked), ""

    def call(self, path, body=None):
        self.calls.append((path, body))
        return self.statuses.pop(0) if path == "/api/fatigue/status" and self.statuses else {}

    def page(self, path, form=None):
        self.pages.append((path, form))
        self.url = "/home" if path in self.locked else path  # a locked page redirects
        return self.reply

    def opened(self):
        return [path for path, form in self.pages if form is None]

    def events(self, kind):
        return [body for path, body in self.calls if body and body.get("kind") == kind]

    def reports(self):
        return [(b["type"], b["action"]) for p, b in self.calls if p == "/api/fatigue/intervention"]


def learner(persona=STEADY, browser=None, answers=None):
    """A learner whose waiting takes no time; `answers` replaces its right/wrong choices."""
    simulated = SimulatedLearner(browser or FakeBrowser(), Persona(persona), [], SETTINGS)
    simulated.wait = lambda seconds: None
    if answers is not None:
        simulated.think = iter(answers).__next__
    return simulated


def test_accepted_break_is_shown_accepted_and_finished():
    simulated = learner(STEADY)
    simulated.take_break("micro_exercise")
    assert simulated.browser.reports() == [("micro_exercise", action) for action in
                                           ("shown", "accepted", "finished")]


def test_dismissed_break():
    simulated = learner(TIRING)
    simulated.take_break("break_menu")
    assert simulated.browser.reports() == [("break_menu", "shown"), ("break_menu", "dismissed")]


def test_no_break_is_taken_while_the_learner_is_away():
    simulated = learner(browser=FakeBrowser(statuses=[{"intervention": "welcome_back"}]))
    simulated.idle = True
    simulated.poll_fatigue()
    assert simulated.browser.reports() == []


def test_missed_card_comes_back_and_counts_as_not_known():
    simulated = learner(answers=[False, True, True, True])
    simulated.study_deck(DECK)
    assert [event["card"] for event in simulated.browser.events("card_answered")] == list("abca")
    assert simulated.browser.calls[-1][1] == {"score": 2}


def test_form_lesson_logs_each_answer_and_submits_right_and_wrong_answers():
    simulated = learner(answers=[True, False])
    simulated.do_form_lesson(QUIZ)
    assert len(simulated.browser.events("item_answered")) == 2
    assert simulated.browser.pages[-1][1] == {"q1": "0", "q2": "0"}


def test_long_pause_reports_inactivity_like_the_page():
    simulated = learner()
    simulated.idle_for(90)
    started, ended = simulated.browser.events("inactivity_started"), simulated.browser.events("inactivity_ended")
    assert len(started) == 1 and ended[0]["seconds"] == 90
    assert not simulated.idle


def test_failed_login_stops_the_learner():
    with pytest.raises(RuntimeError):
        learner(browser=FakeBrowser(logged_in=False)).log_in()


def test_no_break_is_shown_on_a_unit_test_page():
    simulated = learner(browser=FakeBrowser(statuses=[{"intervention": "break_menu"}]))
    simulated.on_test = True
    simulated.poll_fatigue()
    assert simulated.browser.reports() == []


def test_a_locked_page_stops_the_learner():
    simulated = learner(browser=FakeBrowser(locked={"/quiz/quiz"}))
    with pytest.raises(RuntimeError):
        simulated.open_page("/quiz/quiz")


def test_a_failed_test_means_the_lessons_again_until_it_is_passed():
    simulated = learner(answers=[True, True, False, False, True, True, True, True])
    simulated.master_unit(UNIT)
    assert simulated.browser.opened() == ["/quiz/quiz", "/test/u1"] * 2
    assert simulated.passed == {"u1"}


def test_a_passed_unit_is_revised_without_its_test():
    simulated = learner(answers=[True, True])
    simulated.passed.add("u1")
    assert simulated.study_unit(UNIT)
    assert simulated.browser.opened() == ["/quiz/quiz"]
