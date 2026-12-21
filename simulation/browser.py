"""A minimal browser for the simulation: cookies, the CSRF token, forms and JSON calls
against the running app, with the standard library only (urllib)."""
import json
import re
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener

CSRF_META = re.compile(r'<meta name="csrf-token" content="([^"]+)"')


def csrf_token(page, previous=""):
    """The page's CSRF token, or the previous one if the page has none."""
    match = CSRF_META.search(page)
    return match.group(1) if match else previous


class Browser:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))
        self.token = self.url = ""

    def send(self, request):
        """The response text; error statuses (e.g. 403) are returned, not raised.
        `url` keeps the address the reply came from, after any redirect."""
        try:
            with self.opener.open(request) as response:
                self.url = response.geturl()
                return response.read().decode("utf-8")
        except HTTPError as error:
            self.url = error.geturl()
            return error.read().decode("utf-8")

    def page(self, path, form=None):
        """GET a page, or POST a form to it with the CSRF token (redirects are followed)."""
        data = None if form is None else urlencode({**form, "csrf_token": self.token}).encode()
        text = self.send(Request(self.base_url + path, data=data))
        self.token = csrf_token(text, self.token)
        return text

    def call(self, path, body=None):
        """GET an API (body None) or POST JSON to it; the decoded JSON reply, or None."""
        data = None if body is None else json.dumps(body).encode()
        headers = {"Content-Type": "application/json", "X-CSRFToken": self.token}
        text = self.send(Request(self.base_url + path, data=data, headers=headers))
        return json.loads(text) if text.startswith(("{", "[")) else None
