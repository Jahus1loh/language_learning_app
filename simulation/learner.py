"""One simulated learner's session in the running app: sign up, log in, answer the level
survey and KSS, learn for session_seconds, log out. While it learns, the "page" keeps
polling the fatigue status and sending activity summaries, exactly as the real pages do,
and every answer, break and pause is reported with the same calls the browser makes.
Breaks are seen when the learner is at the screen (not during its own pauses), and never
on a unit test's page (the app shows none there). Units are taken as the app opens them."""
import time

from simulation.course import answer, items_of, lesson_path, unit_test_path
from src.lingua.course.grading import passed

LOGGED_IN_MARK = 'action="/logout"'  # the navbar's log-out form, shown only when logged in


class SimulatedLearner:
    def __init__(self, browser, persona, units, settings):
        self.browser, self.persona, self.units = browser, persona, units
        self.run, self.breaks = settings["run"], settings["breaks"]
        self.inactive_seconds = settings["inactive_seconds"]
        self.idle = self.in_break = self.on_test = False
        self.pauses_taken, self.passed, self.notes = set(), set(), []
        self.page_path = "/home"
        self.start_clock()

    # ---- clock and notes ----
    def start_clock(self):
        self.started = self.last_answer = time.monotonic()
        self.next_poll = self.next_activity = 0.0

    def elapsed(self):
        return time.monotonic() - self.started

    def time_left(self):
        return self.run["session_seconds"] - self.elapsed()

    def note(self, text):
        minutes, seconds = divmod(int(self.elapsed()), 60)
        self.notes.append(f"{self.persona.code} {minutes:02d}:{seconds:02d}  {text}")
        print(self.notes[-1], flush=True)

    # ---- the open page: fatigue polls and activity summaries ----
    def wait(self, seconds):
        """Time passes as on an open page: polls and activity summaries go on."""
        end = time.monotonic() + seconds
        while (remaining := end - time.monotonic()) > 0:
            time.sleep(min(remaining, self.run["tick_seconds"]))
            self.tick()

    def tick(self):
        if self.elapsed() >= self.next_poll:
            self.next_poll = self.elapsed() + self.run["poll_seconds"]
            self.poll_fatigue()
        if self.elapsed() >= self.next_activity:
            self.next_activity = self.elapsed() + self.run["activity_seconds"]
            self.send_activity()

    def event(self, kind, **data):
        self.browser.call("/api/events", {"kind": kind, **data})

    def send_activity(self):
        counts = self.persona.activity_counts(self.idle)
        self.event("activity_summary", **counts, scrolls=0, touches=0,
                   seconds=self.run["activity_seconds"], page=self.page_path, visible=True)

    # ---- breaks (interventions) ----
    def poll_fatigue(self):
        status = self.browser.call("/api/fatigue/status") or {}
        kind = status.get("intervention")
        if kind and not (self.in_break or self.idle or self.on_test):
            self.take_break(kind)

    def take_break(self, kind):
        self.in_break = True
        self.report(kind, "shown")
        if self.persona.accepts_breaks():
            self.do_break(kind)
        else:
            self.wait(self.breaks["dismiss_seconds"])
            self.report(kind, "dismissed")
        self.in_break = False
        self.resume_learning()

    def resume_learning(self):
        """Like the page's "learning:resumed": the answer timer starts again after a pause."""
        self.last_answer = time.monotonic()

    def do_break(self, kind):
        choice = self.breaks[kind]["choice"]
        self.report(kind, "accepted", choice)
        self.wait(self.breaks[kind]["seconds"])
        self.report(kind, "finished", choice)

    def report(self, kind, action, choice=""):
        body = {"type": kind, "action": action, "choice": choice}
        self.browser.call("/api/fatigue/intervention", body)
        self.note(f"{kind} {action} {choice}".rstrip())

    # ---- pauses ----
    def take_due_pause(self):
        pause = self.persona.pause_due(self.elapsed(), self.pauses_taken)
        if pause:
            self.pauses_taken.add(pause[0])
            self.idle_for(pause[1])

    def idle_for(self, seconds):
        """No answers, mouse or keys; 'Still there?' after inactive_seconds, as on the page."""
        self.note(f"pause of {seconds} s")
        self.idle = True
        self.wait(min(seconds, self.inactive_seconds))
        if seconds > self.inactive_seconds:
            self.stay_inactive(seconds)
        self.idle = False

    def stay_inactive(self, seconds):
        self.event("inactivity_started", nudge_shown=True, page=self.page_path)
        self.wait(seconds - self.inactive_seconds)
        self.event("inactivity_ended", seconds=seconds, back_by="mousemove",
                   nudge_shown=True, page=self.page_path)
        self.resume_learning()

    # ---- answering ----
    def think(self):
        """Take any due pause, then the time this answer needs; True if it is right."""
        self.take_due_pause()
        self.wait_for_answer(self.persona.answer_seconds(self.elapsed()))
        return self.persona.answers_correctly(self.elapsed())

    def wait_for_answer(self, seconds):
        """Until `seconds` have passed on the answer timer. A break restarts that timer (as
        on the page), so after one the learner still needs its full answer time."""
        while (remaining := seconds - (time.monotonic() - self.last_answer)) > 0:
            self.wait(remaining)

    def ms_since_last_answer(self):
        """Like item-timer.js: from the previous answer, or from opening the page."""
        now = time.monotonic()
        ms, self.last_answer = round((now - self.last_answer) * 1000), now
        return ms

    def answer_item(self, lesson, item):
        correct = self.think()
        self.event("item_answered", lesson=lesson["id"], activity=lesson["type"],
                   item=item["id"], ms=self.ms_since_last_answer())
        return correct

    def answer_card(self, deck, card):
        known = self.think()
        self.event("card_answered", deck=deck["id"], card=card["id"], known=known,
                   ms=self.ms_since_last_answer())
        return known

    # ---- lessons ----
    def open_page(self, path):
        """A redirect elsewhere means the app keeps the page locked: a bug in the script."""
        self.page_path = path
        self.browser.page(path)
        if not self.browser.url.endswith(path):
            raise RuntimeError(f"{self.persona.code}: {path} is locked")
        self.last_answer = time.monotonic()

    def answer_form(self, lesson, items):
        """Every item answered (and timed, like item-timer.js), then the form sent; the score."""
        marks = {item["id"]: self.answer_item(lesson, item) for item in items}
        form = {item["id"]: answer(item, marks[item["id"]]) for item in items}
        self.browser.page(self.page_path, form=form)
        return sum(marks.values())

    def do_form_lesson(self, lesson):
        score = self.answer_form(lesson, items_of(lesson))
        self.note(f"{lesson['id']}: {score}/{len(items_of(lesson))} right")

    def study_deck(self, deck):
        """Like flashcards.js: a missed card comes back three cards later; the deck is
        completed (score = cards known on the first try) only if every card was learned."""
        queue, missed = list(deck["cards"]), set()
        while queue and self.time_left() > 0:
            card = queue.pop(0)
            if not self.answer_card(deck, card):
                missed.add(card["id"])
                queue.insert(min(3, len(queue)), card)
        if not queue:
            self.complete_deck(deck, len(deck["cards"]) - len(missed))

    def complete_deck(self, deck, score):
        self.browser.call(f"{self.page_path}/complete", {"score": score})
        self.note(f"{deck['id']}: {score}/{len(deck['cards'])} known first time")

    def do_lesson(self, lesson):
        self.open_page(lesson_path(lesson))
        if lesson["type"] == "vocabulary":
            return self.study_deck(lesson)
        return self.do_form_lesson(lesson)

    # ---- units and their tests ----
    def sit_test(self, unit):
        self.open_page(unit_test_path(unit))
        return self.answer_form(unit["test"], unit["test"]["questions"])

    def take_test(self, unit):
        """The unit test, with the app's pass rule; True once it is passed."""
        self.on_test = True
        score, total = self.sit_test(unit), len(unit["test"]["questions"])
        self.on_test = False
        outcome = "passed" if passed(score, total) else "failed"
        if outcome == "passed":
            self.passed.add(unit["id"])
        self.note(f"{unit['test']['id']}: {score}/{total} {outcome}")
        return unit["id"] in self.passed

    def study_unit(self, unit):
        """Every lesson of the unit, then its test unless already passed; True if passed."""
        for lesson in unit["lessons"]:
            if self.time_left() <= 0:
                return False
            self.do_lesson(lesson)
        return unit["id"] in self.passed or self.take_test(unit)

    def master_unit(self, unit):
        """The unit again until its test is passed (the next unit stays locked till then)."""
        while self.time_left() > 0:
            if self.study_unit(unit):
                return

    def learn(self):
        """The units in course order; when all are passed, the course again as revision."""
        while self.time_left() > 0:
            for unit in self.units:
                self.master_unit(unit)

    # ---- the whole session ----
    def credentials(self):
        return {"username": self.persona.code, "password": self.run["password"]}

    def sign_up(self):
        """Registers once; on a re-run the account exists and the form just says so."""
        email = f"{self.persona.code.lower()}@{self.run['email_domain']}"
        self.browser.page("/register")
        self.browser.page("/register", form={**self.credentials(), "email": email})

    def log_in(self):
        self.browser.page("/")
        if LOGGED_IN_MARK not in self.browser.page("/", form=self.credentials()):
            raise RuntimeError(f"{self.persona.code} could not log in")

    def answer_surveys(self):
        """First login: level and KSS; later logins only KSS (a finished form redirects)."""
        settings, kss = self.persona.settings, str(self.persona.settings["kss"])
        self.browser.page("/survey", form={"level": settings["level"], "sleepiness": kss})
        self.browser.page("/sleepiness", form={"sleepiness": kss})

    def run_session(self):
        self.sign_up()
        self.log_in()
        self.answer_surveys()
        self.start_clock()
        self.note(f"learning: {self.persona.settings['about']}")
        self.learn()
        self.browser.page("/logout", form={})
        self.note("logged out")
