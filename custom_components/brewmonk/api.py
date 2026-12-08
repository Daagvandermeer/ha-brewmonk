"""Async client for mybrewmonk.eu (session-cookie login, HTML/CSV scraping)."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

import aiohttp

from .const import BASE_URL
from .parser import (
    Brew,
    Equipment,
    Fermentation,
    Measurement,
    parse_csrf,
    parse_data_csv,
    parse_brew,
    parse_equipment,
    parse_fermentations,
)

_LOGGER = logging.getLogger(__name__)
TIMEOUT = aiohttp.ClientTimeout(total=30)


class BrewMonkError(Exception):
    """Generic communication error."""


class BrewMonkAuthError(BrewMonkError):
    """Login failed."""


@dataclass
class BrewMonkData:
    hydrometers: list[Equipment]
    kettles: list[Equipment]
    fermentation: Fermentation | None
    latest: Measurement | None
    first: Measurement | None
    count: int


class BrewMonkClient:
    """Small client that logs in like a browser and keeps the Django session cookie."""

    def __init__(self, session: aiohttp.ClientSession, username: str, password: str) -> None:
        self._session = session
        self._username = username
        self._password = password
        self._logged_in = False
        self._login_lock = asyncio.Lock()

    async def login(self) -> None:
        async with self._login_lock:
            await self._login()

    async def _login(self) -> None:
        url = f"{BASE_URL}/login"
        try:
            async with self._session.get(url, timeout=TIMEOUT) as resp:
                page = await resp.text()
            token = parse_csrf(page)
            if not token:
                raise BrewMonkError("No CSRF token on login page")
            data = {
                "csrfmiddlewaretoken": token,
                "username": self._username,
                "password": self._password,
                "remember_me": "on",
            }
            headers = {"Referer": url, "Origin": BASE_URL}
            async with self._session.post(
                url, data=data, headers=headers, timeout=TIMEOUT, allow_redirects=True
            ) as resp:
                final = str(resp.url)
                await resp.read()
        except aiohttp.ClientError as err:
            raise BrewMonkError(f"Connection error: {err}") from err

        if "/login" in final:
            self._logged_in = False
            raise BrewMonkAuthError("Invalid username or password")
        self._logged_in = True

    async def _get(self, path: str) -> str:
        """GET a page, logging in (again) when the session has expired."""
        for attempt in (1, 2):
            if not self._logged_in:
                await self.login()
            try:
                async with self._session.get(
                    f"{BASE_URL}{path}", timeout=TIMEOUT, allow_redirects=True
                ) as resp:
                    if "/login" in str(resp.url):
                        self._logged_in = False
                        if attempt == 2:
                            raise BrewMonkAuthError("Session rejected after re-login")
                        continue
                    if resp.status == 404:
                        return ""
                    resp.raise_for_status()
                    return await resp.text()
            except aiohttp.ClientError as err:
                raise BrewMonkError(f"Error fetching {path}: {err}") from err
        raise BrewMonkError(f"Could not fetch {path}")

    async def fetch(self) -> BrewMonkData:
        equipment = parse_equipment(await self._get("/equipment"))
        hydrometers = [e for e in equipment if e.is_hydrometer]
        kettles = [e for e in equipment if not e.is_hydrometer]
        fermentations = parse_fermentations(await self._get("/sessions"))
        fermentation = fermentations[0] if fermentations else None
        rows: list[Measurement] = []
        if fermentation:
            rows = parse_data_csv(await self._get(f"/fermentation/{fermentation.id}/data"))
        return BrewMonkData(
            hydrometers=hydrometers,
            kettles=kettles,
            fermentation=fermentation,
            latest=rows[-1] if rows else None,
            first=rows[0] if rows else None,
            count=len(rows),
        )

    async def fetch_brew(self) -> Brew | None:
        """Live state of the active brew session, or None when not brewing."""
        return parse_brew(await self._get("/brew"))
