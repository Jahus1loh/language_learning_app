# Survey codebook: typing the paper questionnaires into `survey.csv`

The pre-test and post-test sheets ([questionnaire.md](questionnaire.md) in Polish,
[questionnaire_en.md](questionnaire_en.md) in English; same question numbers) are typed into
`src/lingua/data/survey.csv` (git-ignored, because it is participant data). Start it from the
header in `analysis/survey_template.csv`:

    cp analysis/survey_template.csv src/lingua/data/survey.csv

## Rules
- One row per session, in the column order of the template. A person's second session is a
  second row with the same `participant` and `session` = 2.
- **Single choice:** type the number of the ticked box, counting from 1 at the top of the
  list (codes below).
- **Select all that apply:** one 0/1 column per box (1 = ticked). If "none of the above" is
  ticked, type 0 in all of that question's columns.
- **Missing answer** (nothing ticked, unreadable, skipped): leave the cell empty, never 0.
- Decimals with a dot (`7.5`). Text with commas goes in double quotes.
- Save as UTF-8 with commas. Excel set to Polish saves CSV with semicolons, so use
  "CSV UTF-8 (Comma delimited)", Google Sheets or a text editor.

## Columns

| Column | Q | Values |
|---|---|---|
| `participant` | 1 | participant code = app login, e.g. `P01A` |
| `session` | exp. | this person's session number, 1 = first (matched with the app sessions in login order) |
| `blinks_counted` | exp. | blinks the experimenter counted during the 60 s camera calibration (whole number; empty if not counted) |
| `age` | 2 | years, whole number |
| `gender` | 3 | 1 female, 2 male, 3 other / prefer not to say |
| `vision` | 4 | 1 none, 2 glasses with anti-reflective coating, 3 glasses without it / not sure, 4 contact lenses |
| `cefr` | 5 | 1 A1–A2, 2 B1, 3 B2, 4 C1–C2 (self-reported) |
| `use_freq` | 6 | 1 daily, 2 a few times a week, 3 a few times a month, 4 less than once a month (higher = less use) |
| `sleep_h` | 7 | hours slept last night, e.g. `7.5` |
| `meal` | 8 | 1 less than 1 h ago, 2 1–3 h, 3 more than 3 h |
| `caffeine` | 9 | 0/1 coffee, tea or yerba mate |
| `energy` | 9 | 0/1 energy drink |
| `nicotine` | 9 | 0/1 nicotine |
| `meds` | 9 | 0/1 medication affecting alertness or sleepiness |
| `kss_pre` | 10 | KSS before, 1 (extremely alert) – 9 (fighting sleep) |
| `mental_pre` | 11 | mental fatigue before, 1 (fully rested) – 10 (extremely exhausted) |
| `kss_post` | 12 | KSS after, 1–9 |
| `mental_post` | 13 | mental fatigue after, 1–10 |
| `tlx_mental` | 14 | NASA-TLX mental demand, 1 (very low) – 20 (very high) |
| `tlx_physical` | 14 | physical demand, 1–20 |
| `tlx_temporal` | 14 | temporal demand, 1–20 |
| `tlx_performance` | 14 | performance, 1 (perfectly) – 20 (very badly); already reversed, so higher = worse like the other five |
| `tlx_effort` | 14 | effort, 1–20 |
| `tlx_frustration` | 14 | frustration, 1–20 |
| `diff_vocab` | 15 | difficulty from unfamiliar vocabulary, 1 (not at all) – 5 (extremely) |
| `diff_grammar` | 15 | complex grammar, 1–5 |
| `diff_pace` | 15 | length / pace of the texts, 1–5 |
| `diff_translate` | 15 | translating in one's head, 1–5 |
| `sym_eyes` | 16 | 0/1 burning, itching or dry eyes |
| `sym_blur` | 16 | 0/1 blurred vision |
| `sym_head` | 16 | 0/1 headache |
| `sym_neck` | 16 | 0/1 neck or shoulder stiffness |
| `int_helped` | 17 | "the breaks helped me rest", 1 (strongly disagree) – 5 (strongly agree); empty if no break appeared |
| `int_disturbed` | 17 | "the breaks got in the way", 1–5; empty if no break appeared |
| `distraction` | 18 | 1 no, 2 yes, briefly (1–2 times), 3 yes, multiple times |
| `dist_phone` | 18 | 0/1 phone notification (all four `dist_*` are 0 when `distraction` is 1) |
| `dist_noise` | 18 | 0/1 noise in the room |
| `dist_person` | 18 | 0/1 another person in the room |
| `dist_other` | 18 | 0/1 other (its text goes into `comments`) |
| `camera_effect` | 19 | 1 didn't pay attention to the camera, 2 only at the very beginning, 3 controlled my behaviour most of the time |
| `tech_ok` | 20 | 1 app worked smoothly, 2 minor problems, 3 serious problems |
| `light_ok` | 21 | 1 lighting comfortable, 2 not comfortable |
| `comments` | 18, 20–22 | free text, each part prefixed with its question, e.g. `Q20: page froze once; Q22: bigger font` |

## Derived values (computed in the analysis, not typed in)
- RTLX (raw NASA-TLX) = mean of the six `tlx_*` columns.
- Δkss = `kss_post − kss_pre`; Δmental = `mental_post − mental_pre`.
- Teacher's data-quality hint: flag participants with `distraction = 3` or `energy = 1` and
  check whether the results change without them.
