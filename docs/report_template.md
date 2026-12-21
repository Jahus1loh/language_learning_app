# Szablon raportu końcowego (ok. 8 stron)

Szablon zawiera: (A) strukturę raportu z budżetem stron, (B) metodykę badania pilotażowego
krok po kroku, (C) przygotowanie danych, (D) analizę z listą wykresów i tabel, powiązanych
z plikami CSV z eksportu (`uv run python -m src.lingua.export`, opis kolumn w README →
*Pilot study*). Ankieta uczestnika: [questionnaire.md](questionnaire.md).

Założenia badania: jedna grupa (interwencje zawsze włączone), poniżej 10 uczestników,
8 minut nauki, kalibracja 60 s, dwa laptopy (A i B). Wnioski są więc **opisowe
i eksploracyjne**: raport opisuje, jak zachowuje się wskaźnik zmęczenia i jak uczestnicy
reagują na interwencje, ale nie twierdzi, że interwencje zmniejszają zmęczenie (brak
warunku kontrolnego).

---

## A. Struktura raportu

| Rozdział | Strony | Zawartość |
|---|---|---|
| 1. Wstęp | 0,5 | problem, cel, pytania badawcze |
| 2. Mierzalne wskaźniki zmęczenia | 1,25 | przegląd wskaźników (wdrożone i niewdrożone), wymagania i ograniczenia sprzętowe |
| 3. System | 1,25 | schemat blokowy, kurs i ankieta poziomu, ocena zmęczenia, interwencje, dane |
| 4. Metodyka badania | 1 | uczestnicy, procedura, ankieta, przygotowanie danych, analiza |
| 5. Wyniki | 2,25 | 4–5 wykresów, 2 tabele (sekcja D) |
| 6. Dyskusja i ograniczenia | 1,25 | interpretacja, ograniczenia pomiaru i badania |
| 7. Wnioski i dalsze prace | 0,5 | odpowiedzi na pytania badawcze, co dalej |
| Bibliografia | — | |

### 1. Wstęp
- Problem: [zmęczenie obniża skuteczność nauki; w nauce online nikt go nie zauważa].
- Cel: zaprojektowanie i pilotażowe sprawdzenie aplikacji do nauki angielskiego, która
  wykrywa zmęczenie (kamera + zachowanie) i reaguje przerywnikami.
- Pytania badawcze:
  - **P1.** Czy wskaźnik zmęczenia aplikacji zgadza się z subiektywną oceną (KSS, zmęczenie
    psychiczne 1–10, NASA-TLX)?
  - **P2.** Jak zmieniają się wskaźniki zmęczenia (kamera, czas odpowiedzi, aktywność) w trakcie sesji?
  - **P3.** Jak uczestnicy reagują na interwencje (przyjęcie, odrzucenie, ocena w ankiecie)?
  - **P4.** Czy warunki pomiaru (liczba klatek na sekundę, widoczność twarzy, oświetlenie)
    były wystarczające dla wskaźników z kamery?

### 2. Mierzalne wskaźniki zmęczenia (dyskusja w ramach założeń projektowych)
Założenie projektowe: zwykła kamera laptopa (RGB, ok. 30 FPS), analiza lokalnie, bez
dodatkowych czujników. Dla każdego wskaźnika: co mierzy, jak, czy jest wdrożony i jakich
warunków wymaga.

**Tab. A. Przegląd wskaźników**

| Grupa | Wskaźnik | Co świadczy o zmęczeniu | Metoda | W aplikacji | Wymagania / ograniczenia |
|---|---|---|---|---|---|
| Oczy | **PERCLOS** | % czasu z powiekami zamkniętymi ≥ 80% rośnie | EAR z punktów MediaPipe, okno 60 s | ✅ | stała ≥ 25–30 FPS, twarz widoczna, okulary dają odblaski |
| Oczy | **Mrugnięcia** (częstość, czas) | więcej i dłuższe mrugnięcia; uwaga: duże obciążenie poznawcze *hamuje* mruganie | progi EAR, min./maks. czas mrugnięcia | ✅ częstość (czas trwania liczony tylko do odrzucania fałszywych mrugnięć 0,05–1 s, niezapisywany) | mrugnięcie trwa 100–400 ms → przy < 20 FPS część mrugnięć jest gubiona |
| Oczy | **EAR** (rozwarcie oka) | oczy mniej otwarte | stosunek wysokości do szerokości oka | ✅ | zależy od kąta głowy i budowy oka → konieczna bazowa |
| Oczy | Stabilność spojrzenia, sakkady | dryf spojrzenia, wolniejsze sakkady | środek tęczówki względem kącików oka | ❌ | wysoka rozdzielczość i FPS, dobre oświetlenie |
| Oczy | Pupillometria | źrenica rośnie z wysiłkiem umysłowym | średnica tęczówki/źrenicy | ❌ | niska rozdzielczość kamery laptopa, zmienne światło zmienia źrenicę |
| Twarz | **Ziewanie (MAR)** | ziewnięcia częstsze | stosunek otwarcia ust, min. czas trwania | ✅ | mowa/śmiech dają fałszywe alarmy; ludzie powstrzymują ziewanie przed kamerą |
| Głowa | Pozycja głowy (pitch/yaw/roll) | opadanie głowy, zsuwanie się na krześle | `cv2.solvePnP` na punktach twarzy | ❌ (możliwe z istniejących punktów) | wymaga modelu 3D twarzy i parametrów kamery (przybliżonych) |
| Twarz | Jednostki ruchu (FACS, Action Units) | marszczenie brwi (wysiłek), rozluźnienie mięśni (wyczerpanie) | OpenFace | ❌ | ciężki model, dobre oświetlenie |
| Fizjologia | Tętno (rPPG) | wzrost przy stresie, spadek przy znużeniu | ROI czoła, średnie RGB, filtr 0,7–4 Hz, FFT (CHROM/POS, pyVHR) | ❌ | stałe 30 FPS, równomierne światło, brak ruchu głowy |
| Fizjologia | HRV (rPPG) | spadek HRV = obciążenie układu nerwowego | odstępy między uderzeniami z sygnału rPPG | ❌ | jak tętno, a do tego dłuższe okno (≥ 1–2 min) i bardzo czysty sygnał |
| Zachowanie | **Czas odpowiedzi** | spowolnienie względem wcześniejszych odpowiedzi | czas od pokazania pytania do odpowiedzi | ✅ | zależy od trudności zadania → porównanie w obrębie typu ćwiczenia |
| Zachowanie | **Poprawność** | spadek % poprawnych | ostatnie odpowiedzi vs wcześniejsze | ✅ | mało odpowiedzi w krótkiej sesji |
| Zachowanie | **Przerwy, bezczynność** | długie przerwy bez odpowiedzi / bez ruchu myszy | przerwy 60–120 s; brak aktywności 60 s | ✅ | czytanie tekstu też daje przerwę → osobne progi |

**Ograniczenia sprzętowe i warunki pomiaru** (opisać w tekście, z liczbami z P4):
- **Oświetlenie**: słabe lub nierówne światło obniża wykrywalność twarzy i dokładność EAR;
  całkowicie zaburza rPPG i śledzenie tęczówki.
- **Liczba klatek na sekundę**: mrugnięcie trwa 100–400 ms, więc przy niskim FPS część
  mrugnięć umyka; rPPG wymaga stabilnych 30 FPS. W danych: rzeczywisty FPS każdego okna
  (sekcja C, krok 5).
- **Ruch**: ruchy głowy zmieniają geometrię oka (EAR) i wprowadzają szum do rPPG.
- **Okulary**: odblaski utrudniają wykrycie powiek; soczewki zmieniają częstość mrugania.
- **Kalibracja (bazowa)**: tempo mrugania i rozwarcie oczu są indywidualne → pomiar
  zaczyna się od 60 s fazy bazowej (zalecane 1–2 min; kompromis z długością sesji).
- **Obciążenie poznawcze vs zmęczenie**: trudne zadanie obniża mruganie, a zmęczenie je
  podnosi — te same wskaźniki mogą działać w przeciwnych kierunkach.

Uzasadnienie wyboru: wdrożono wskaźniki działające na zwykłej kamerze i lekkim modelu
(MediaPipe) w czasie rzeczywistym oraz wskaźniki behawioralne, które nie zależą od
oświetlenia. Pozostałe (sakkady, źrenice, AU, rPPG/HRV) wymagają lepszego sprzętu lub
warunków i zostały opisane jako dalsze prace.

### 3. System
- **Rys. 1. Schemat blokowy** (od lewej do prawej):
  1. Akwizycja obrazu: OpenCV, kamera laptopa (~30 FPS), w osobnym wątku.
  2. Ekstrakcja cech twarzy: MediaPipe Face Mesh (478 punktów).
  3. Obliczenia geometryczne: EAR, MAR → mrugnięcia, PERCLOS, ziewnięcia (okna 60 s).
  4. Uśrednianie: okna 15 s → MySQL `vision_metrics`; pierwsze 60 s → wartości bazowe.
  5. Wynik kamery: odchylenie od bazowej (0–1).
  6. Równolegle: wynik behawioralny z odpowiedzi (spowolnienie, poprawność, przerwy).
  7. Fuzja (0,6 kamera / 0,4 zachowanie) → poziom low / medium / high (progi 0,35 / 0,65).
  8. Decyzja o interwencji → przeglądarka (karta lub okno przerwy); każdy krok logowany.
  *(Alternatywa dla kroku 7 w dalszych pracach: prosty model ML, np. Random Forest,
  na wektorze cech z okna 30–60 s, uczony na danych z badań.)*
- Kurs: jednostki A2/B1/B2, ankieta poziomu przy pierwszym logowaniu, odblokowywanie.
- Interwencje: *medium* → ćwiczenie oczu/oddechu; *high* → przerwa (odpoczynek,
  ćwiczenia, film, lżejsza treść); karta powitalna po 2 min; „Still there?” po 60 s bezczynności.
- Dane i prywatność: obraz analizowany lokalnie, zapisywane tylko średnie z okien,
  pseudonimizacja (kod uczestnika), zgoda RODO art. 9.

### 4. Metodyka badania
Treść z sekcji B i C poniżej, w skrócie.

### 5. Wyniki
Kolejność: Tab. 1 → P4 (jakość pomiaru, Tab. 2) → P1 (Rys. 3, 4) → P2 (Rys. 2, 5) → P3 (Rys. 6).
Jakość pomiaru na początku, bo od niej zależy, które dane z kamery można interpretować.

### 6. Dyskusja i ograniczenia
- Interpretacja P1–P4, odniesienie do Tab. A.
- Ograniczenia pomiaru: oświetlenie, FPS, okulary, ruch (z liczbami z Tab. 2).
- Ograniczenia badania: mała próba (n < 10); brak grupy kontrolnej; krótka sesja (8 min)
  — mało czasu na narastanie zmęczenia; bazowa 60 s zamiast 1–2 min; samoocena;
  efekt kamery (pytanie 19 ankiety); dwa różne laptopy (kamery); progi i wagi ustawione
  eksperckie, nie wyuczone.

### 7. Wnioski i dalsze prace
- Odpowiedzi na P1–P4 w 1–2 zdaniach każda.
- Dalej: warunek kontrolny (interwencje włączone/wyłączone, układ wewnątrzosobniczy),
  dłuższe sesje i bazowa 2 min, pozycja głowy z istniejących punktów, rPPG przy dobrym
  oświetleniu, model ML zamiast progów.

---

## B. Metodyka badania pilotażowego — krok po kroku

### B1. Przed badaniem
1. Oba laptopy przygotowane według README → *Pilot study* (`DEVICE_ID=A` / `B`, schemat bazy).
2. Przenieść deweloperski `events.jsonl` (`Rename-Item ... events_dev.jsonl`) i zapisać
   najwyższy deweloperski `account_id` na każdym laptopie.
3. Formularz zgody: [consent_form.md](consent_form.md) (wersja angielska:
   [consent_form_en.md](consent_form_en.md)); podpisany przechowywać osobno od danych.
4. Ankieta na papierze: [questionnaire.md](questionnaire.md) (wersja angielska:
   [questionnaire_en.md](questionnaire_en.md)), arkusz pre-test i arkusz post-test.
5. **Kod uczestnika** = login konta w aplikacji: `P01A`, `P02A`, … (`P01B`, … na laptopie B).
   Ten sam kod wpisuje się na ankiecie. Eksport zapisuje kod w `participants.csv` (kolumna
   `code`; loginy niebędące kodem nie są eksportowane), więc łączenie jest automatyczne.
6. Te same warunki dla wszystkich: pora dnia [np. 10–14], oświetlenie twarzy z przodu,
   odległość od kamery ok. 50–70 cm, bez okna za plecami uczestnika.

### B2. Przebieg sesji (ok. 18 min na osobę)
| Krok | Czas | Co się dzieje | Dane |
|---|---|---|---|
| 1 | 2 min | zgoda, instrukcja | formularz zgody |
| 2 | 3 min | **ankieta część I** (metryczka, KSS przed, zmęczenie 1–10) | ankieta |
| 3 | 1 min | logowanie na konto z kodem, ankieta poziomu + KSS w aplikacji | `level_chosen`, `sleepiness_rated` |
| 4 | 1 min | włączenie kamery, zgoda w aplikacji, **kalibracja 60 s** (uczestnik patrzy na ekran, czyta instrukcję) | `camera_sessions` |
| 5 | **8 min** (stałe) | nauka: dowolne lekcje od poziomu „Start here” | odpowiedzi, kamera, aktywność, interwencje |
| 6 | 0,5 min | wylogowanie | `session_ended` |
| 7 | 4 min | **ankieta część II i III** (KSS po, zmęczenie 1–10, NASA-TLX, trudności, objawy, przerywniki, pytania kontrolne) | ankieta |

Stały czas nauki (8 min mierzone przez eksperymentatora) ułatwia porównanie sesji.
Część II wypełnia się od razu po nauce, zanim uczestnik odpocznie. Eksperymentator nie
pomaga i nie przerywa; notuje nietypowe zdarzenia (np. telefon, zmiana oświetlenia).

---

## C. Przygotowanie danych

1. **Eksport** na obu laptopach: `uv run python -m src.lingua.export`; skopiować foldery
   `export/A` i `export/B` do jednego katalogu analizy.
2. **Połączenie**: złączyć pliki A i B (`bind_rows` w R, `pd.concat` w Pythonie);
   `participant = device + "-" + account_id`; kod uczestnika z kolumny `code` w `participants.csv`.
3. **Filtrowanie**: usunąć konta deweloperskie (`account_id` ≤ zapisany próg) i sesje bez
   `session_started`.
4. **Czas sesji**: dla każdego `session_id` czas względny `t_rel = t − t(session_started)` w
   sekundach; dla porównań między osobami także czas znormalizowany 0–1.
5. **Jakość kamery** (P4), dla każdego okna z `vision_metrics.csv`:
   - rzeczywisty FPS = `frames / face_coverage / window_seconds` (`frames` liczy tylko
     klatki z twarzą; przy `face_coverage = 0` FPS nieznany),
   - widoczność twarzy = `face_coverage`;
   - okna z `face_coverage < 0,5` lub FPS < 15 wyłączyć z analizy wskaźników kamery
     (i podać, ile ich było).
6. **Wynik zmęczenia**: z `fatigue_sample` (co 10 s): `score`, `camera`, `behaviour`, `level`;
   puste wartości = brak danych (np. przed końcem kalibracji), nie zero.
7. **Ankieta**: przepisać do `survey.csv` (kolumny i kody w [survey_codebook.md](survey_codebook.md)); RTLX = średnia
   6 wymiarów NASA-TLX; `Δkss = kss_post − kss_pre`, `Δmental = mental_post − mental_pre`.
8. KSS z aplikacji (`sleepiness_rated`) służy jako kontrola zgodności z KSS przed z ankiety.

---

## D. Analiza, wykresy i tabele

Przy n < 10: statystyki opisowe (mediana, min–max), wykresy dla każdego uczestnika
osobno, korelacja Spearmana tylko jako wskazówka (podać n, bez mocnych wniosków).
Oś X na wykresach czasowych: sekundy sesji lub czas znormalizowany.

### Tabele
- **Tab. 1. Uczestnicy i sesje** (jeden wiersz na uczestnika): kod, laptop, wiek, korekcja
  wzroku, deklarowany poziom (CEFR), wybrany poziom w aplikacji, sen [h], KSS przed/po,
  zmęczenie 1–10 przed/po, RTLX, liczba odpowiedzi, % poprawnych, liczba interwencji
  (pokazane / przyjęte), średni wynik zmęczenia.
  Źródła: `survey.csv`, `events.csv`, `participants.csv`.
- **Tab. 2. Jakość pomiaru kamery (P4)** (jeden wiersz na uczestnika): mediana FPS, mediana
  `face_coverage`, % okien wyłączonych, okulary (tak/nie), oświetlenie komfortowe (pyt. 21),
  efekt kamery (pyt. 19). Źródła: `vision_metrics.csv`, `survey.csv`.

### Wykresy główne (wybrać 4–5)
| Rys. | Pytanie | Wykres | Dane |
|---|---|---|---|
| **2** | P1, P2 | **Oś czasu jednego uczestnika**: linie `score`, `camera`, `behaviour` (0–1) w czasie, poziome linie progów 0,35/0,65, pionowe znaczniki interwencji, zacienione okresy bezczynności. Najważniejszy rysunek — pokazuje całą pętlę. | `events.csv` (`fatigue_sample`, `intervention_*`, `inactivity_*`) |
| **3** | P1 | **Przed → po**: KSS i zmęczenie 1–10 (dwa panele, punkty na osobę połączone linią) | `survey.csv` |
| **4** | P1 | **Wynik aplikacji vs subiektywna ocena**: średni wynik zmęczenia z ostatnich 2 min vs KSS po (lub Δkss, RTLX); punkt = uczestnik, ρ Spearmana i n w podpisie | `events.csv` + `survey.csv` |
| **5** | P2 | **Wynik zmęczenia w czasie dla wszystkich**: cienka linia na uczestnika + pogrubiona mediana, czas znormalizowany 0–1 | `events.csv` (`fatigue_sample`) |
| **6** | P3 | **Reakcje na interwencje**: słupki skumulowane wg typu (`micro_exercise`, `break_menu`, `welcome_back`): przyjęte / odrzucone / dokończone; obok mediana odpowiedzi z pyt. 17 | `events.csv` (`intervention_*`) + `survey.csv` |

### Wykresy dodatkowe (do załącznika)
| Wykres | Dane |
|---|---|
| FPS i `face_coverage` w czasie dla każdego uczestnika (uzupełnienie Tab. 2) | `vision_metrics.csv` |
| Wskaźniki kamery względem bazowej (PERCLOS, mrugnięcia/min jako różnica od `baseline_*`) | `vision_metrics.csv` + `camera_sessions.csv` |
| Profil NASA-TLX: 6 wymiarów, punkt na uczestnika + mediana | `survey.csv` |
| Czas odpowiedzi (`ms`) w kolejnych odpowiedziach, osobno dla typów aktywności | `events.csv` (`item_answered`, `card_answered`) |
| Aktywność myszy (`mouse_px`, `keys`) co 15 s, z okresami bezczynności | `events.csv` (`activity_summary`) |
| Wynik zmęczenia 60 s przed interwencją vs 60 s po jej zakończeniu (opisowo) | `events.csv` |
| Objawy po sesji (pyt. 16): liczba osób z każdym objawem | `survey.csv` |

### Kroki analizy
1. Tab. 1: opis próby.
2. **P4**: Tab. 2; ile okien kamery odrzucono i dlaczego (FPS, twarz niewidoczna, okulary).
3. **P1**: Rys. 3 i 4; u ilu osób KSS/zmęczenie wzrosły i czy wyższy wynik aplikacji szedł
   w parze z wyższą oceną subiektywną; uwzględnić RTLX (obciążenie zadaniem).
4. **P2**: Rys. 2 (typowy uczestnik, pozostali w załączniku) i Rys. 5; czy wynik rośnie
   w czasie, który składnik (kamera / zachowanie) częściej decydował.
5. **P3**: Rys. 6; ile interwencji przyjęto, które odrzucano, jak je oceniono.
6. Dyskusja: zestawić P1–P4 z Tab. A i ograniczeniami.

### Szkic kodu (Python)
```python
import pandas as pd

events = pd.concat([pd.read_csv(f"export/{d}/events.csv") for d in "AB"])
events["participant"] = events["device"] + "-" + events["account_id"].astype(str)
starts = events[events.kind == "session_started"].set_index("session_id")["t"]
events["t_rel"] = events["t"] - events["session_id"].map(starts)

vision = pd.concat([pd.read_csv(f"export/{d}/vision_metrics.csv") for d in "AB"])
vision["fps"] = vision["frames"] / vision["face_coverage"] / vision["window_seconds"]  # Tab. 2

samples = events[events.kind == "fatigue_sample"]          # Rys. 2, 4, 5
shown = events[events.kind == "intervention_shown"]         # znaczniki na Rys. 2
survey = pd.read_csv("survey.csv")                          # Rys. 3, 4, Tab. 1
```

---

## Bibliografia (do uzupełnienia)
- Åkerstedt, T., Gillberg, M. (1990). Subjective and objective sleepiness in the active individual. *International Journal of Neuroscience*, 52, 29–37.
- Hart, S. G., Staveland, L. E. (1988). Development of NASA-TLX (Task Load Index). W: *Human Mental Workload*, 139–183.
- Soukupová, T., Čech, J. (2016). Real-time eye blink detection using facial landmarks. *21st Computer Vision Winter Workshop*.
- Wierwille, W. W. i in. (1994). Research on vehicle-based driver status/performance monitoring (PERCLOS). NHTSA.
- Lugaresi, C. i in. (2019). MediaPipe: A framework for building perception pipelines. arXiv:1906.08172.
- de Haan, G., Jeanne, V. (2013). Robust pulse rate from chrominance-based rPPG (CHROM). *IEEE Trans. Biomedical Engineering*, 60(10).
- Wang, W. i in. (2017). Algorithmic principles of remote PPG (POS). *IEEE Trans. Biomedical Engineering*, 64(7).
- [źródła z Raportu przejściowego]
