"""Watches a page for problems the UI does not show: JS exceptions, console errors
and failing HTTP responses from the app under test."""

import json
from urllib.parse import urlparse

import allure
from playwright.sync_api import ConsoleMessage, Page, Response


class BrowserHealth:
    def __init__(self, page: Page, app_url: str):
        self.app_host = urlparse(app_url).netloc
        self.js_exceptions: list[str] = []
        self.console_errors: list[str] = []
        self.http_errors: list[str] = []
        page.on("pageerror", lambda error: self.js_exceptions.append(str(error)))
        page.on("console", self._on_console)
        page.on("response", self._on_response)

    def _is_app(self, url: str) -> bool:
        # Third-party telemetry and fonts fail on their own; they are not app defects.
        return urlparse(url).netloc == self.app_host

    def _on_console(self, message: ConsoleMessage):
        if message.type == "error" and self._is_app(message.location.get("url", "")):
            self.console_errors.append(message.text)

    def _on_response(self, response: Response):
        if response.status >= 400 and self._is_app(response.url):
            self.http_errors.append(f"{response.status} {response.request.method} {response.url}")

    @property
    def problems(self) -> dict[str, list[str]]:
        return {
            "JS exceptions": self.js_exceptions,
            "console errors": self.console_errors,
            "HTTP errors": self.http_errors,
        }

    def attach(self):
        allure.attach(
            json.dumps(self.problems, indent=2),
            name="browser health",
            attachment_type=allure.attachment_type.JSON,
        )

    def assert_healthy(self):
        self.attach()
        found = {kind: items for kind, items in self.problems.items() if items}
        assert not found, "Browser reported problems:\n" + "\n".join(
            f"- {kind}: {item}" for kind, items in found.items() for item in items
        )
