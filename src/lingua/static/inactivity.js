// "Still there?" (pilot study). After inactive_seconds without mouse, keys, scroll or touch
// it logs inactivity_started, shows the corner card and, if the tab is in the background,
// blinks the tab title. The card is missing on unit tests (nothing is shown there) and is
// not shown while an intervention is open. The next activity hides it and logs
// inactivity_ended with how long the learner was inactive, and sends "learning:resumed"
// so the answer timers do not count the pause (the server still sees it as an idle gap).
(function () {
  const settings = document.currentScript.dataset;
  const inactiveMs = Number(settings.inactiveMs);
  const blinkMs = Number(settings.blinkMs);
  const nudge = document.getElementById("still-there");
  const card = document.getElementById("intervention-card");
  const dialog = document.getElementById("intervention-dialog");
  const TITLE = document.title;
  const AWAY_TITLE = "⏸ Still there?";
  let lastActive = performance.now();
  let idleTimer = null;
  let blinkTimer = null;
  let inactive = null;  // { since, nudge_shown } while the learner is inactive

  function report(kind, data) {
    postJSON("/api/events", { kind, ...data }).catch(() => {});
  }

  function interventionOpen() {
    return Boolean((card && !card.hidden) || (dialog && dialog.open));
  }

  function canNudge() {
    return Boolean(nudge) && !interventionOpen();
  }

  // ---- tab title, while the tab is in the background ----
  function blinkTitle() {
    if (document.visibilityState === "visible") return;
    blinkTimer = setInterval(() => {
      document.title = document.title === TITLE ? AWAY_TITLE : TITLE;
    }, blinkMs);
  }

  function stopBlink() {
    clearInterval(blinkTimer);
    document.title = TITLE;
  }

  // ---- inactive and back ----
  function becomeInactive() {
    const shown = canNudge();
    inactive = { since: lastActive, nudge_shown: shown };
    if (shown) {
      nudge.hidden = false;
      blinkTitle();
    }
    report("inactivity_started", { nudge_shown: shown, page: location.pathname });
  }

  function becomeActive(event) {
    const seconds = (performance.now() - inactive.since) / 1000;
    report("inactivity_ended", { seconds: Math.round(seconds), back_by: event.type,
                                 nudge_shown: inactive.nudge_shown, page: location.pathname });
    inactive = null;
    if (nudge) nudge.hidden = true;
    stopBlink();
    document.dispatchEvent(new CustomEvent("learning:resumed"));
  }

  function onActivity(event) {
    if (inactive) becomeActive(event);
    lastActive = performance.now();
    clearTimeout(idleTimer);
    idleTimer = setTimeout(becomeInactive, inactiveMs);
  }

  // The welcome-back card takes over the corner when it appears.
  function yieldToInterventions() {
    if (!card || !nudge) return;
    const hideNudge = () => { if (!card.hidden) nudge.hidden = true; };
    new MutationObserver(hideNudge).observe(card, { attributeFilter: ["hidden"] });
  }

  const passive = { passive: true, capture: true };
  ["mousemove", "mousedown", "keydown", "scroll", "touchstart"].forEach((type) => {
    document.addEventListener(type, onActivity, passive);
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") stopBlink();
  });
  yieldToInterventions();
  idleTimer = setTimeout(becomeInactive, inactiveMs);
})();
