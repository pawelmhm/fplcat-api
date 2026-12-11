"""Python client for the FPL Cat API: Fantasy Premier League predicted points from the FPL Cat model.

    from fplcat import FplCat

    fc = FplCat()                       # free, no key: next gameweek
    data = fc.next_gameweek()
    top = sorted(data["players"], key=lambda p: p["xp"], reverse=True)[:10]

    fc = FplCat(api_key="...")          # or set FPLCAT_API_KEY
    six = fc.projections()              # next 6 gameweeks
    injuries = fc.injuries()

Full reference: docs/api.md, or https://fplcat.com/developers/api.md
Credit "Projections: FPL Cat model" with a link to https://fplcat.com wherever you publish the numbers.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Any

__version__ = "0.1.0"
__all__ = ["FplCat", "FplCatError"]

BASE_URL = "https://fplcat.com/api/v1"


class FplCatError(Exception):
    """The API answered with an error. `status` is the HTTP status, the message is the API's own explanation."""

    def __init__(self, status: int, message: str, retry_after: str | None = None):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message
        self.retry_after = retry_after


class FplCat:
    """Client for https://fplcat.com/api/v1.

    Without a key only `next_gameweek()` works (free, no sign-up). The keyed endpoints (6 gameweeks, the
    prediction record, injuries) need a key from https://fplcat.com/developers/keys (FPL Cat Pro). Keep the key on
    the server, in the FPLCAT_API_KEY environment variable; never ship it in browser or mobile code.
    """

    def __init__(self, api_key: str | None = None, base_url: str = BASE_URL, timeout: float = 30):
        self.api_key = api_key if api_key is not None else os.environ.get("FPLCAT_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # Free

    def next_gameweek(self) -> dict[str, Any]:
        """Next gameweek's projections for every player (~670). Free, no key.

        Returns {gameweek, deadline, computed_at, players: [{id, name, team, position, price, status, fixtures, xp,
        expected_minutes, play_chance, start_chance, p_return, p_haul, p_blank}]}. `id` is FPL's element id.
        """
        return self._get("/projections", keyed=False)

    def next_gameweek_csv(self) -> str:
        """The same as next_gameweek(), as CSV text (one row per player)."""
        return self._get("/projections", {"format": "csv"}, keyed=False, raw=True)

    # With a key

    def projections(self) -> dict[str, Any]:
        """The next 6 gameweeks for every player, highest 6-gameweek total first, with a points breakdown."""
        return self._get("/partner/projections")

    def projections_csv(self) -> str:
        """The next 6 gameweeks as CSV text: one row per player and gameweek."""
        return self._get("/partner/projections", {"format": "csv"}, raw=True)

    def record(self, gw: int | None = None) -> dict[str, Any]:
        """The prediction record: the graded gameweeks, or with `gw` every player's frozen projection vs what happened."""
        return self._get("/partner/record", {"gw": gw} if gw is not None else None)

    def injuries(self) -> dict[str, Any]:
        """The injury list, most-owned first, with FPL's flag and the FPL Cat return estimate."""
        return self._get("/partner/injuries")

    def injury_changes(self, since: int | str | datetime | None = None) -> dict[str, Any]:
        """Injury changes since `since` (unix seconds, ISO 8601 or a datetime; up to 14 days back), newest first.

        Store the newest change's `at` and pass it next time. Unconfirmed reports have `confirmed: false`: show
        them as reports, not facts.
        """
        if isinstance(since, datetime):
            since = since.isoformat()
        return self._get("/partner/injuries/changes", {"since": since} if since is not None else None)

    # Internals

    def _get(self, path: str, params: dict[str, Any] | None = None, keyed: bool = True, raw: bool = False) -> Any:
        url = self.base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"User-Agent": f"fplcat-python/{__version__}", "Accept": "text/csv" if raw else "application/json"}
        if keyed:
            if not self.api_key:
                raise FplCatError(
                    401,
                    "This endpoint needs an API key: set FPLCAT_API_KEY or pass api_key. Keys come with FPL Cat Pro "
                    "(https://fplcat.com/developers/keys). next_gameweek() is free without one.",
                )
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            text = error.read().decode("utf-8", "replace")
            try:
                message = json.loads(text).get("error", text)
            except ValueError:
                message = text or error.reason
            raise FplCatError(error.code, message, error.headers.get("Retry-After")) from None
        return body if raw else json.loads(body)
