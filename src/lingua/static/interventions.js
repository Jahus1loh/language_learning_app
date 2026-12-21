// Interventions (przerywniki, stage E3). fatigue.js sends every status as a
// "fatigue:status" event. When the server suggests an intervention it is shown here:
// the micro exercise and welcome-back in the corner card, the break menu in a dialog.
// Every step is reported to /api/fatigue/intervention for the evaluation. Closing sends
// "learning:resumed", so the answer timers do not count the break as answering time.
(function () {
  const card = document.getElementById("intervention-card");
  const dialog = document.getElementById("intervention-dialog");
  if (!card || !dialog) return;
  const WATCH_URL = "https://www.youtube.com/watch?v=";
  let content = null;   // exercises, videos and rest length, fetched once
  let open = null;      // type of the intervention on screen
  let choice = "";      // what the learner started (exercise id, rest, video:<id>)
  let timer = null;
  let warm = null;      // welcome-back cards and the current index

  // ---- reporting and content ----
  function report(action) {
    const body = { type: open, action, choice: choice.slice(0, 40) };
    return postJSON("/api/fatigue/intervention", body).catch(() => {});
  }

  async function loadContent() {
    if (!content) content = await (await fetch("/api/fatigue/content")).json();
    return content;
  }

  function accept(chosen) {
    choice = chosen;
    report("accepted");
  }

  // ---- showing and closing ----
  function holder() {
    return open === "break_menu" ? dialog : card;
  }

  function part(name) {
    return holder().querySelector(`[data-part="${name}"]`);
  }

  function show(templateName) {
    const view = document.getElementById(`tpl-${templateName}`).content.cloneNode(true);
    holder().querySelector("[data-body]").replaceChildren(view);
    if (holder() === card) card.hidden = false;
    else if (!dialog.open) dialog.showModal();
  }

  function close() {
    clearInterval(timer);
    [card, dialog].forEach((box) => box.querySelector("[data-body]").replaceChildren());
    card.hidden = true;
    if (dialog.open) dialog.close();
    open = null;
    choice = "";
    document.dispatchEvent(new CustomEvent("learning:resumed"));
  }

  function end(action) {
    report(action);
    close();
  }

  // ---- timed steps (exercises, workout, rest) ----
  function totalSeconds(steps) {
    return steps.reduce((sum, step) => sum + step.seconds, 0);
  }

  function renderStep(run) {
    part("step").textContent = run.steps[run.index].text;
    part("clock").textContent = `${run.left} s`;
    part("progress").value = run.elapsed / totalSeconds(run.steps);
  }

  function tick(run) {
    run.left -= 1;
    run.elapsed += 1;
    if (run.left <= 0) run.index += 1;
    if (run.index === run.steps.length) return end("finished");
    if (run.left <= 0) run.left = run.steps[run.index].seconds;
    renderStep(run);
  }

  function runSteps(title, steps) {
    show("steps");
    part("title").textContent = title;
    const run = { steps, index: 0, left: steps[0].seconds, elapsed: 0 };
    renderStep(run);
    timer = setInterval(() => tick(run), 1000);
  }

  function startExercise(exercise) {
    accept(exercise.id);
    runSteps(exercise.title, exercise.steps);
  }

  // ---- micro exercise: the learner picks one ----
  function choiceButton(exercise) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn";
    button.dataset.action = "exercise";
    button.dataset.id = exercise.id;
    button.textContent = `${exercise.title} · ${totalSeconds(exercise.steps)} s`;
    return button;
  }

  async function openMicro() {
    const { exercises } = await loadContent();
    show("micro");
    const micro = exercises.filter((exercise) => exercise.intervention === "micro_exercise");
    part("choices").replaceChildren(...micro.map(choiceButton));
  }

  // ---- break menu: rest, workout or funny video ----
  async function openBreak(status) {
    await loadContent();
    show("break");
    if (status.review) showReview(status.review);
  }

  function showReview(deck) {
    part("review").textContent = `review the "${deck.title}" flashcards`;
    part("review").href = deck.url;
    part("review").dataset.deck = deck.id;
    part("lighter").hidden = false;
  }

  async function startReview(link) {
    choice = `review:${link.dataset.deck}`;
    await report("accepted");
    await report("finished");
    window.location.assign(link.href);
  }

  function startRest(button) {
    accept("rest");
    runSteps(button.dataset.title, [{ text: button.dataset.text, seconds: content.rest_seconds }]);
  }

  function startWorkout() {
    startExercise(content.exercises.find((exercise) => exercise.intervention === "workout"));
  }

  function startVideo() {
    const video = content.videos[Math.floor(Math.random() * content.videos.length)];
    accept(`video:${video.id}`);
    show("video");
    part("title").textContent = video.title;
    part("length").textContent = `${video.seconds} s`;
    part("link").href = WATCH_URL + encodeURIComponent(video.id);
  }

  // ---- welcome-back: a few easy flashcards ----
  function showWarmupCard() {
    const current = warm.cards[warm.index];
    if (!current) return end("finished");
    part("front").textContent = current.front;
    part("back").textContent = current.back;
    part("back").hidden = part("next").hidden = true;
    part("flip").hidden = false;
  }

  function openWelcome(status) {
    warm = { cards: status.warmup ? status.warmup.cards : [], index: 0 };
    show("welcome");
    part("deck").textContent = status.warmup ? status.warmup.title : "";
    part("cards").hidden = !warm.cards.length;
    part("continue").hidden = Boolean(warm.cards.length);
    if (warm.cards.length) showWarmupCard();
  }

  function flipWarmupCard() {
    if (!choice) accept("warmup");
    part("back").hidden = part("next").hidden = false;
    part("flip").hidden = true;
  }

  function nextWarmupCard() {
    warm.index += 1;
    showWarmupCard();
  }

  // ---- wiring ----
  const OPENERS = { micro_exercise: openMicro, break_menu: openBreak, welcome_back: openWelcome };
  const ACTIONS = {
    dismiss: () => end("dismissed"),
    finish: () => end("finished"),
    exercise: (button) => startExercise(content.exercises.find((e) => e.id === button.dataset.id)),
    rest: startRest,
    workout: startWorkout,
    video: startVideo,
    review: startReview,
    flip: flipWarmupCard,
    next: nextWarmupCard,
  };

  function isTyping() {
    const field = document.activeElement;
    return Boolean(field && field.matches("input[type=text], input:not([type]), textarea"));
  }

  async function onStatus(event) {
    const type = event.detail.intervention;
    if (!OPENERS[type] || open || isTyping()) return;
    open = type;
    try {
      await OPENERS[type](event.detail);
      report("shown");
    } catch {
      close();  // e.g. the content could not be loaded; try again on a later status
    }
  }

  function onClick(event) {
    const button = event.target.closest("[data-action]");
    if (!button) return;
    event.preventDefault();  // links too: the review link logs first, then navigates
    ACTIONS[button.dataset.action](button);
  }

  document.addEventListener("fatigue:status", onStatus);
  [card, dialog].forEach((box) => box.addEventListener("click", onClick));
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    end("dismissed");
  });
})();
