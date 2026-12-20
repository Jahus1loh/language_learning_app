"""Matches camera rows to login sessions: a row belongs to the learner's last
session_started before it (the camera stops when the learner logs out)."""
from bisect import bisect_right
from collections import defaultdict


def session_starts(events):
    """{account_id: [(t, session_id), ...]} in time order, from session_started events."""
    starts = defaultdict(list)
    for event in events:
        if event["kind"] == "session_started":
            starts[event.get("account_id")].append((event["t"], event.get("session_id")))
    return {account_id: sorted(times) for account_id, times in starts.items()}


def session_at(starts, account_id, t):
    """The login session running at time t, or None if it started before session ids."""
    if t is None:
        return None
    times = starts.get(account_id, [])
    index = bisect_right([start for start, _ in times], float(t)) - 1
    return times[index][1] if index >= 0 else None
