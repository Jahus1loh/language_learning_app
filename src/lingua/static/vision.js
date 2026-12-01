// Navbar camera indicator (stage E2). Polls /api/vision/status and shows the live
// measurements next to the learner's baseline. Video never leaves the camera thread.
(function () {
  const root = document.getElementById("vision");
  if (!root) return;
  const pollMs = Number(root.dataset.pollMs);
  const tolerance = Number(root.dataset.tolerance);
  const part = (name) => root.querySelector(`[data-vision="${name}"]`);
  const LABELS = { off: "Camera off", calibrating: "Calibrating", tracking: "Tracking", no_face: "No face" };
  const STATUS = {
    off: "The camera is off.",
    calibrating: "Learning your normal values. Keep studying as usual.",
    tracking: "Tracking. Values are compared with your baseline from this session.",
    no_face: "No face visible. Check the lighting and sit in front of the camera.",
  };
  const METRICS = [
    ["ear", "Eye openness (EAR)", 3, ""],
    ["mar", "Mouth opening (MAR)", 3, ""],
    ["blinks_per_minute", "Blinks / min", 0, ""],
    ["perclos", "Eyes closed (PERCLOS)", 1, "%"],
    ["yawns_per_minute", "Yawns / min", 0, ""],
  ];
  const START_FAILED = "The camera could not be started.";
  let timer = null;
  let current = { state: "off", consent: false, available: true };

  function format(value, digits, unit) {
    return value == null ? "–" : value.toFixed(digits) + unit;
  }

  function arrow(live, base) {
    if (live == null || base == null) return "";
    if (Math.abs(live - base) <= Math.abs(base) * tolerance) return "→";
    return live > base ? "↑" : "↓";
  }

  function cell(row, text) {
    row.insertCell().textContent = text;
  }

  function metricRow([key, label, digits, unit], live, base) {
    const row = document.createElement("tr");
    [label, format(live[key], digits, unit), arrow(live[key], base[key]),
     format(base[key], digits, unit)].forEach((text) => cell(row, text));
    return row;
  }

  function renderMetrics(status) {
    const live = status.live || {};
    const base = status.baseline || {};
    part("metrics").replaceChildren(...METRICS.map((m) => metricRow(m, live, base)));
    part("table").hidden = status.state === "off";
  }

  function clock(seconds) {
    return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  }

  function label(status) {
    const text = LABELS[status.state];
    return status.state === "calibrating" ? `${text} ${clock(status.seconds_left)}` : text;
  }

  function renderState(status) {
    part("dot").dataset.state = status.state;
    part("label").textContent = label(status);
    part("status").textContent = status.available ? STATUS[status.state]
      : "Camera monitoring is not installed on this server.";
  }

  function renderSwitch(status) {
    const button = part("switch");
    button.textContent = status.state === "off" ? "Turn camera on" : "Turn camera off";
    button.disabled = !status.available;
  }

  function render(status) {
    current = status;
    renderState(status);
    renderMetrics(status);
    renderSwitch(status);
  }

  function schedule() {
    clearTimeout(timer);
    if (current.state !== "off") timer = setTimeout(refresh, pollMs);
  }

  async function refresh() {
    try {
      const response = await fetch("/api/vision/status");
      if (response.ok) render(await response.json());
    } finally {
      schedule();
    }
  }

  function showError(message) {
    part("error").textContent = message;
    part("error").hidden = !message;
  }

  async function startCamera() {
    showError("");
    const response = await postJSON("/api/vision/start", {});
    const body = await response.json().catch(() => ({ error: START_FAILED }));
    if (!response.ok) return showError(body.error);
    render({ ...current, ...body });
    schedule();
  }

  async function stopCamera() {
    await postJSON("/api/vision/stop", {});
    refresh();
  }

  function onSwitch() {
    if (current.state !== "off") return stopCamera();
    if (!current.consent) return part("consent").showModal();
    startCamera();
  }

  async function onConsentClosed() {
    if (part("consent").returnValue !== "accept") return;
    await postJSON("/api/vision/consent", {});
    current.consent = true;
    startCamera();
  }

  function setPanel(open) {
    part("toggle").setAttribute("aria-expanded", open);
    document.getElementById("vision-panel").hidden = !open;
  }

  function onDocumentClick(event) {
    if (!root.contains(event.target)) setPanel(false);
  }

  part("toggle").addEventListener("click", () => setPanel(document.getElementById("vision-panel").hidden));
  part("switch").addEventListener("click", onSwitch);
  part("consent").addEventListener("close", onConsentClosed);
  document.addEventListener("click", onDocumentClick);
  document.addEventListener("keydown", (event) => event.key === "Escape" && setPanel(false));
  refresh();
})();
