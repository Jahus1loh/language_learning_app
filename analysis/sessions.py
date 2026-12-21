"""One row per learning session: participant, code, session number (1 = the person's first
login), start, end and length, joined with that session's questionnaire row."""
from analysis.frames import with_columns


def device_of(participant):
    """'A-7' -> 'A' (device names may be longer: 'SIM-2' -> 'SIM')."""
    return participant.str.rsplit("-", n=1).str[0]


def session_bounds(events):
    grouped = events.groupby(["participant", "session_id"])["t"]
    return grouped.agg(start="min", end="max").reset_index()


def numbered(sessions):
    """session = 1, 2, … in start order within each participant."""
    sessions = sessions.sort_values("start").reset_index(drop=True)
    return sessions.assign(session=sessions.groupby("participant").cumcount() + 1)


def by_participant(participants, column):
    """{participant: column value} from participants.csv (code, level)."""
    return participants.drop_duplicates("participant").set_index("participant")[column]


def session_table(events, participants):
    sessions = numbered(session_bounds(events))
    who = sessions["participant"]
    return sessions.assign(code=who.map(by_participant(participants, "code")),
                           level=who.map(by_participant(participants, "level")),
                           device=device_of(who), seconds=sessions["end"] - sessions["start"])


def with_survey(sessions, survey):
    """Each session's questionnaire row, matched on code and session number (blank = 1)."""
    if survey is None:
        return sessions
    keyed = with_columns(survey.rename(columns={"participant": "code"}), ["session"])
    keyed = keyed.assign(session=keyed["session"].fillna(1).astype(int))
    return sessions.merge(keyed, on=["code", "session"], how="left")
