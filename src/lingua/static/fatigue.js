// Fatigue level inside the camera panel (stage E3). Polls /api/fatigue/status;
// clicking "Fatigue" shows the camera and answer scores behind the level.
(function () {
  const box = document.getElementById("fatigue");
  if (!box) return;
  const pollMs = Number(box.dataset.pollMs);
  const part = (name) => box.querySelector(`[data-fatigue="${name}"]`);
  const COLLECTING = "collecting data…";

  function percent(score) {
    return score == null ? COLLECTING : `${Math.round(score * 100)}%`;
  }

  function cameraText(status) {
    return status.camera_on ? percent(status.camera) : "camera off";
  }

  function render(status) {
    part("level").textContent = status.level || COLLECTING;
    part("level").dataset.level = status.level || "";
    part("camera").textContent = cameraText(status);
    part("behaviour").textContent = percent(status.behaviour);
  }

  function markTests(status) {
    document.querySelectorAll("[data-fatigue-later]").forEach((note) => {
      note.hidden = status.level !== "high";
    });
  }

  function announce(status) {
    render(status);
    markTests(status);
    document.dispatchEvent(new CustomEvent("fatigue:status", { detail: status }));
  }

  async function refresh() {
    try {
      const response = await fetch("/api/fatigue/status");
      if (response.ok) announce(await response.json());
    } finally {
      setTimeout(refresh, pollMs);
    }
  }

  refresh();
})();
