// Shared helper for sending JSON to the server with the CSRF token.
function csrfToken() {
  return document.querySelector('meta[name="csrf-token"]').content;
}

function postJSON(url, body) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
    body: JSON.stringify(body),
  });
}
