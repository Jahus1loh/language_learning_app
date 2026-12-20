// Mouse, keyboard, scroll and touch activity (pilot study). Every summary interval, and
// when the page is left, the counts are sent as an "activity_summary" event. The server
// logs them for the analysis but keeps them out of the fatigue score.
// Only counts are sent: never which keys were pressed, never where the mouse was.
(function () {
  const summaryMs = Number(document.currentScript.dataset.summaryMs);
  let counts = emptyCounts();
  let startedAt = performance.now();
  let lastPoint = null;

  function emptyCounts() {
    return { mouse_px: 0, clicks: 0, keys: 0, scrolls: 0, touches: 0 };
  }

  function onMove(event) {
    const point = { x: event.clientX, y: event.clientY };
    if (lastPoint) counts.mouse_px += Math.hypot(point.x - lastPoint.x, point.y - lastPoint.y);
    lastPoint = point;
  }

  function counter(name) {
    return () => { counts[name] += 1; };
  }

  function summary() {
    const seconds = (performance.now() - startedAt) / 1000;
    return { kind: "activity_summary", ...counts, mouse_px: Math.round(counts.mouse_px),
             seconds: Math.round(seconds * 10) / 10, page: location.pathname,
             visible: document.visibilityState === "visible" };
  }

  function send(options) {
    const body = summary();
    counts = emptyCounts();
    startedAt = performance.now();
    postJSON("/api/events", body, options).catch(() => {});
  }

  const passive = { passive: true, capture: true };
  document.addEventListener("mousemove", onMove, passive);
  document.addEventListener("mousedown", counter("clicks"), passive);
  document.addEventListener("keydown", counter("keys"), passive);
  document.addEventListener("scroll", counter("scrolls"), passive);
  document.addEventListener("touchstart", counter("touches"), passive);
  window.addEventListener("pagehide", () => send({ keepalive: true }));
  setInterval(send, summaryMs);
})();
