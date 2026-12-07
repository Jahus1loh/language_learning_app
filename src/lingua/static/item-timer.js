// Logs how long the learner took to answer each item of a lesson form
// (response time, report section 3.3). Time is measured from the previous
// answer, or from page load for the first one.
(function () {
  const form = document.querySelector("form[data-lesson]");
  if (!form) return;
  const answered = new Set();
  let last = performance.now();

  function logAnswer(itemId) {
    const now = performance.now();
    postJSON("/api/events", { kind: "item_answered", lesson: form.dataset.lesson,
                              activity: form.dataset.activity, item: itemId,
                              ms: Math.round(now - last) }).catch(() => {});
    last = now;
  }

  form.addEventListener("change", (event) => {
    const item = event.target.closest("[data-item]");
    if (!item || answered.has(item.dataset.item)) return;
    answered.add(item.dataset.item);
    logAnswer(item.dataset.item);
  });
})();
