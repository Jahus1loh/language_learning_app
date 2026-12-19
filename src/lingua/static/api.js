// Shared helper for sending JSON to the server with the CSRF token.
function csrfToken() {
  return document.querySelector('meta[name="csrf-token"]').content;
}

// options are extra fetch options, e.g. { keepalive: true } when the page is being left.
function postJSON(url, body, options = {}) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
    body: JSON.stringify(body),
    ...options,
  });
}
