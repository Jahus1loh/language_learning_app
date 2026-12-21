"""The report's figures (PNG): Rys. 2 one session's timeline, Rys. 3 before → after,
Rys. 4 app score vs KSS, Rys. 5 every session over normalised time with the median,
Rys. 6 intervention outcomes, Rys. 7 blinks counted vs measured. One y-axis each, thin
lines, colours in the fixed order of [figures] colours, every series named on the chart."""
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from analysis.figure_data import (
    OUTCOMES,
    inactive_periods,
    intervention_outcomes,
    median_line,
    normalised,
    outcome_counts,
    samples,
    shown,
    spread,
)
from analysis.stats import correlation

TEXT, GRID, SHADE, LIGHT_LINE, INK = "#333333", "#e5e5e5", "#dddddd", "#b8c2cc", "#1a1a1a"
LINES = [("score", "wynik łączny"), ("camera", "kamera"), ("behaviour", "zachowanie")]
BREAK_NAMES = {"micro_exercise": "ćwiczenie", "break_menu": "przerwa", "welcome_back": "powrót"}
TYPE_NAMES = {"micro_exercise": "mikroćwiczenie", "break_menu": "menu przerwy",
              "welcome_back": "powitanie po powrocie"}
PAIRS = [("kss_pre", "kss_post", "KSS (1–9)", 9),
         ("mental_pre", "mental_post", "zmęczenie psychiczne (1–10)", 10)]


# ---- common look ----
def style(ax):
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=TEXT, labelsize=8)


def new_figure(size, panels=1):
    figure = Figure(figsize=size, layout="constrained")
    axes = figure.subplots(1, panels)
    for ax in axes if panels > 1 else [axes]:
        style(ax)
    return figure, axes


def thresholds(ax, figures):
    """Dashed grey lines at the fatigue level thresholds, named at the left."""
    for value, name in zip(figures["thresholds"], ("próg: średni", "próg: wysoki")):
        ax.axhline(value, color=figures["threshold_colour"], linestyle="--", linewidth=1)
        ax.text(0.005, value + 0.01, name, transform=ax.get_yaxis_transform(),
                color=TEXT, fontsize=7, va="bottom")


def session_labels(rows):
    codes = rows["code"].fillna(rows["participant"])
    return [f"{code} s{int(session)}" for code, session in zip(codes, rows["session"])]


def title(ax, text):
    ax.set_title(text, color=TEXT, fontsize=9, loc="left")


# ---- Rys. 2: one session's timeline ----
def mark_breaks(ax, events):
    """Inactive periods shaded; each intervention shown as a dotted line with its name."""
    for start, end in inactive_periods(events):
        ax.axvspan(start, end, color=SHADE, linewidth=0)
    for minutes, kind in zip(shown(events)["minutes"], shown(events)["type"]):
        ax.axvline(minutes, color=TEXT, linewidth=0.8, linestyle=":")
        ax.text(minutes, 1.01, BREAK_NAMES.get(kind, kind), transform=ax.get_xaxis_transform(),
                color=TEXT, fontsize=7, rotation=90, ha="center", va="bottom")


def end_labels(ax, data):
    """Each line's name at its last point, nudged apart so the names never overlap."""
    ends = {label: data[column].dropna().iloc[-1] for column, label in LINES
            if data[column].notna().any()}
    for label, y in zip(ends, spread(list(ends.values()), 0.06)):
        ax.text(data["minutes"].max(), y, f" {label}", color=TEXT, fontsize=7, va="center")


def finish_timeline(ax, heading, figures):
    thresholds(ax, figures)
    ax.set(ylim=(0, 1), xlabel="czas sesji [min]", ylabel="wynik zmęczenia (0–1)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncols=3, frameon=False, fontsize=8)
    title(ax, heading)


def timeline(events, heading, figures):
    figure, ax = new_figure((7.2, 3.6))
    data = samples(events)
    for (column, label), colour in zip(LINES, figures["colours"]):
        ax.plot(data["minutes"], data[column], color=colour, linewidth=figures["line_width"],
                label=label, zorder=3 if column == "score" else 2)  # the combined score on top
    mark_breaks(ax, events)
    end_labels(ax, data)
    finish_timeline(ax, heading, figures)
    return figure


# ---- Rys. 3: before → after ----
def paired_lines(ax, rows, before, after, figures):
    pairs = rows.dropna(subset=[before, after])
    for start, end in zip(pairs[before], pairs[after]):
        ax.plot([0, 1], [start, end], color=figures["colours"][0],
                linewidth=figures["line_width"], marker="o", markersize=6)
    for label, y in zip(session_labels(pairs), spread(pairs[after].tolist(), 0.45)):
        ax.text(1.06, y, label, color=TEXT, fontsize=7, va="center")


def before_after(rows, figures):
    figure, axes = new_figure((7.2, 3.6), panels=2)
    for ax, (before, after, name, top) in zip(axes, PAIRS):
        paired_lines(ax, rows, before, after, figures)
        ax.set(ylim=(0.5, top + 0.5), xlim=(-0.2, 1.45), xticks=[0, 1],
               xticklabels=["przed", "po"], ylabel=name)
    title(axes[0], "Przed i po sesji (linia = sesja)")
    return figure


# ---- Rys. 4: app score vs KSS ----
def labelled_points(ax, pairs, x, y, figures):
    ax.scatter(pairs[x], pairs[y], s=64, color=figures["colours"][0], edgecolors="white",
               linewidths=2, zorder=3)
    for label, px, py in zip(session_labels(pairs), pairs[x], pairs[y]):
        ax.annotate(label, (px, py), xytext=(6, 4), textcoords="offset points", fontsize=7, color=TEXT)


def rho_text(test):
    if test["statistic"] != test["statistic"]:  # NaN: fewer than 3 sessions
        return f"ρ Spearmana: za mało danych (n = {test['n']})"
    return f"ρ Spearmana = {test['statistic']:.2f} (p = {test['p']:.2f}), n = {test['n']}"


def score_vs_kss(rows, figures):
    figure, ax = new_figure((5.2, 4.0))
    pairs = rows.dropna(subset=["kss_post", "last_fatigue"])
    labelled_points(ax, pairs, "kss_post", "last_fatigue", figures)
    thresholds(ax, figures)
    ax.set(xlim=(0.5, 9.5), ylim=(-0.03, 1), xlabel="KSS po sesji (1–9)",
           ylabel="wynik zmęczenia, ostatnie 2 min")
    title(ax, rho_text(correlation("", rows["last_fatigue"], rows["kss_post"])))
    return figure


# ---- Rys. 5: every session on normalised time ----
def session_lines(ax, data):
    for _, session in data.groupby("session_id"):
        ax.plot(session["progress"], session["score"], color=LIGHT_LINE, linewidth=1)
    ax.plot([], [], color=LIGHT_LINE, linewidth=1, label="pojedyncze sesje")


def all_sessions(events, figures):
    figure, ax = new_figure((7.2, 3.6))
    data = normalised(samples(events))
    session_lines(ax, data)
    median = median_line(data, figures["time_bins"])
    ax.plot(median.index, median.to_numpy(), color=figures["colours"][0], linewidth=2.5, label="mediana")
    thresholds(ax, figures)
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="czas sesji (znormalizowany 0–1)", ylabel="wynik zmęczenia (0–1)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncols=2, frameon=False, fontsize=8)
    return figure


# ---- Rys. 6: intervention outcomes ----
def stacked_bars(ax, counts, figures):
    names, left = [TYPE_NAMES.get(kind, kind) for kind in counts.index], [0] * len(counts)
    for outcome, colour in zip(OUTCOMES, figures["colours"]):
        bars = ax.barh(names, counts[outcome], left=left, color=colour, edgecolor="white",
                       linewidth=2, height=0.5, label=outcome)
        ax.bar_label(bars, labels=[str(v) if v else "" for v in counts[outcome]],
                     label_type="center", color=INK, fontsize=8)
        left = [a + b for a, b in zip(left, counts[outcome])]


def outcomes_chart(events, figures):
    counts = outcome_counts(intervention_outcomes(events))
    if counts.empty:
        return None
    figure, ax = new_figure((6.4, 2.8))
    stacked_bars(ax, counts, figures)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set(xlabel="liczba pokazanych interwencji")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncols=3, frameon=False, fontsize=8)
    return figure


# ---- Rys. 7: blinks counted vs measured ----
def blink_check(rows, figures):
    pairs = rows.dropna(subset=["blinks_counted", "blinks_detected"])
    if pairs.empty:
        return None
    figure, ax = new_figure((4.8, 4.4))
    top = max(pairs["blinks_counted"].max(), pairs["blinks_detected"].max()) + 5
    ax.plot([0, top], [0, top], color=figures["threshold_colour"], linestyle="--", linewidth=1)
    labelled_points(ax, pairs, "blinks_counted", "blinks_detected", figures)
    ax.set(xlim=(0, top), ylim=(0, top), xlabel="mrugnięcia policzone przez obserwatora (60 s)",
           ylabel="mrugnięcia/min zmierzone (kalibracja)", title="Linia przerywana: zgodność idealna")
    return figure


# ---- all figures ----
def timelines(rows, events, figures):
    """Rys. 2 for every session (the report shows a typical one, the rest go to the appendix)."""
    return {f"rys2_os_czasu_{label.replace(' ', '_')}.png":
            timeline(events[events["session_id"] == session_id], f"Sesja {label}", figures)
            for label, session_id in zip(session_labels(rows), rows["session_id"])}


def figure_files(rows, events, figures):
    """{file name: figure} for every figure that has data."""
    files = {**timelines(rows, events, figures), "rys3_przed_po.png": before_after(rows, figures),
             "rys4_wynik_vs_kss.png": score_vs_kss(rows, figures),
             "rys5_wszystkie_sesje.png": all_sessions(events, figures),
             "rys6_interwencje.png": outcomes_chart(events, figures),
             "rys7_mrugniecia.png": blink_check(rows, figures)}
    return {name: figure for name, figure in files.items() if figure is not None}
