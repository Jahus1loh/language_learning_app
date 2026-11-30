// Word chips for sentence ordering: clicking a chip appends its word to the
// answer box and disables it; "Clear" empties the box and re-enables chips.
function appendWord(input, chip) {
  input.value = `${input.value} ${chip.textContent}`.trim();
  chip.disabled = true;
  input.dispatchEvent(new Event("change", { bubbles: true }));
}

function clearSentence(input, chips) {
  input.value = "";
  chips.forEach((chip) => { chip.disabled = false; });
  input.focus();
}

document.querySelectorAll("[data-words]").forEach((group) => {
  const input = document.getElementById(group.dataset.words);
  const chips = group.querySelectorAll(".chip:not(.chip-clear)");
  chips.forEach((chip) => chip.addEventListener("click", () => appendWord(input, chip)));
  group.querySelector(".chip-clear").addEventListener("click", () => clearSentence(input, chips));
});
