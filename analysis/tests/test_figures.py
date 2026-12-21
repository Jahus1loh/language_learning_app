import pandas as pd

from analysis import figures
from analysis.settings import section

FIGURES = section("figures")


def events():
    """One session: two fatigue samples, a break and an inactive period."""
    rows = [{"kind": "fatigue_sample", "t_rel": 10.0, "score": 0.2, "camera": 0.3, "behaviour": 0.1},
            {"kind": "fatigue_sample", "t_rel": 300.0, "score": 0.5, "camera": 0.6, "behaviour": 0.4},
            {"kind": "intervention_shown", "t_rel": 200.0, "type": "micro_exercise"},
            {"kind": "intervention_finished", "t_rel": 240.0, "type": "micro_exercise"},
            {"kind": "inactivity_ended", "t_rel": 280.0, "seconds": 70}]
    return pd.DataFrame(rows).assign(session_id="s1", t=lambda frame: frame["t_rel"])


def rows():
    return pd.DataFrame({"session_id": ["s1"], "code": ["P01A"], "participant": ["A-8"],
                         "session": [1], "kss_pre": [3], "kss_post": [6], "mental_pre": [2],
                         "mental_post": [5], "last_fatigue": [0.5], "blinks_counted": [15],
                         "blinks_detected": [13.0]})


def test_every_figure_is_made_for_a_session_with_data():
    names = set(figures.figure_files(rows(), events(), FIGURES))
    assert names == {"rys2_os_czasu_P01A_s1.png", "rys3_przed_po.png", "rys4_wynik_vs_kss.png",
                     "rys5_wszystkie_sesje.png", "rys6_interwencje.png", "rys7_mrugniecia.png"}


def test_figures_without_interventions_or_blink_counts_are_left_out():
    quiet = events()[events()["kind"] == "fatigue_sample"]
    names = set(figures.figure_files(rows().assign(blinks_counted=None), quiet, FIGURES))
    assert "rys6_interwencje.png" not in names and "rys7_mrugniecia.png" not in names
