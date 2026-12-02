"""Pure parsing helpers for the myBrewMonk website (no Home Assistant imports).

The site is server-rendered Django HTML. The only machine-readable endpoint is
/fermentation/<id>/data, which returns CSV with a JSON-encoded header per column.
"""

from __future__ import annotations

import csv
import html
import io
import json
import re
from dataclasses import dataclass, field
from datetime import datetime

CSRF_RE = re.compile(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"')
FERMENTATION_RE = re.compile(
    r'href="/fermentation/(\d+)".*?<h1>\s*(.*?)\s*</h1>', re.DOTALL
)
TAG_RE = re.compile(r"<[^>]+>")

# Column names used by the CSV header -> our keys
COLUMN_KEYS = {
    "SG": "gravity",
    "Temperature": "temperature",
    "Battery Voltage": "battery_voltage",
}


def _clean(text: str) -> str:
    return " ".join(html.unescape(TAG_RE.sub(" ", text)).split())


def parse_csrf(page: str) -> str | None:
    """Return the first CSRF token on a page."""
    m = CSRF_RE.search(page)
    return m.group(1) if m else None


@dataclass
class Fermentation:
    id: int
    name: str


def parse_fermentations(page: str) -> list[Fermentation]:
    """Parse the /sessions page into fermentation sessions, newest (highest id) first."""
    seen: dict[int, Fermentation] = {}
    for m in FERMENTATION_RE.finditer(page):
        fid = int(m.group(1))
        if fid not in seen:
            seen[fid] = Fermentation(fid, _clean(m.group(2)))
    return sorted(seen.values(), key=lambda f: f.id, reverse=True)


@dataclass
class Equipment:
    """One card on the /equipment page (a kettle or a hydrometer)."""

    title: str
    type: str | None = None
    serial: str | None = None
    firmware: str | None = None
    wifi_quality: str | None = None
    name: str | None = None
    power: float | None = None  # rated heating power in W (kettles)
    network: str | None = None  # "Connected to:" network name (kettles)
    online: bool | None = None  # from "Connected to: <network> - ONLINE/OFFLINE"
    extra: dict[str, str] = field(default_factory=dict)

    @property
    def is_hydrometer(self) -> bool:
        return "hydrometer" in f"{self.type or ''} {self.title}".lower()


# Backwards-compatible alias
Hydrometer = Equipment


def parse_equipment(page: str) -> list[Equipment]:
    """Parse every equipment card (kettles and hydrometers) from /equipment."""
    result: list[Equipment] = []
    for block in page.split('<section class="Info">')[1:]:
        block = block.split("</section>", 1)[0]
        h2 = re.search(r"<h2>(.*?)</h2>", block, re.DOTALL)
        eq = Equipment(title=_clean(h2.group(1)) if h2 else "Brew Monk")
        for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", block, re.DOTALL):
            key = _clean(dt).rstrip(":").lower()
            # The name <dd> also contains a hidden edit form; take the span only
            if "<form" in dd:
                span = re.search(r"<span[^>]*>(.*?)</span>", dd, re.DOTALL)
                dd = span.group(1) if span else re.sub(r"<form.*?</form>", "", dd, flags=re.DOTALL)
            value = _clean(dd)
            if key == "type":
                eq.type = value
            elif key == "serialnumber":
                eq.serial = value
            elif key == "firmware version":
                eq.firmware = value
            elif key == "wifi quality":
                eq.wifi_quality = value.lower()
            elif key == "name":
                eq.name = None if value in ("", "?") else value
            elif key == "power":
                m = re.search(r"([\d.,]+)", value)
                eq.power = float(m.group(1).replace(",", ".")) if m else None
            elif key == "connected to":
                net, sep, status = value.rpartition(" - ")
                if sep and status.upper() in ("ONLINE", "OFFLINE"):
                    eq.network = net.strip() or None
                    eq.online = status.upper() == "ONLINE"
                else:
                    eq.network = value or None
            else:
                eq.extra[key] = value
        result.append(eq)
    return result


def parse_hydrometers(page: str) -> list[Equipment]:
    return [e for e in parse_equipment(page) if e.is_hydrometer]


def parse_kettles(page: str) -> list[Equipment]:
    return [e for e in parse_equipment(page) if not e.is_hydrometer]


@dataclass
class Measurement:
    time: datetime
    values: dict[str, float]


def parse_data_csv(text: str) -> list[Measurement]:
    """Parse /fermentation/<id>/data CSV into measurements (oldest first)."""
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        return []
    keys: list[str | None] = [None]
    for col in header[1:]:
        try:
            name = json.loads(col).get("name", col)
        except (ValueError, AttributeError):
            name = col
        keys.append(COLUMN_KEYS.get(name, name.lower().replace(" ", "_")))

    rows: list[Measurement] = []
    for row in reader:
        if not row or not row[0]:
            continue
        try:
            ts = datetime.fromisoformat(row[0].strip())
        except ValueError:
            continue
        values: dict[str, float] = {}
        for key, raw in zip(keys[1:], row[1:]):
            if key and raw not in ("", "None", "nan"):
                try:
                    values[key] = float(raw)
                except ValueError:
                    pass
        rows.append(Measurement(ts, values))
    return rows


def sg_to_plato(sg: float) -> float:
    """Standard cubic SG -> °Plato conversion."""
    return -616.868 + 1111.14 * sg - 630.272 * sg**2 + 135.997 * sg**3


def battery_percent(voltage: float) -> int:
    """Rough single-cell Li-ion estimate (3.3 V empty, 4.15 V full)."""
    pct = (voltage - 3.3) / (4.15 - 3.3) * 100
    return int(max(0, min(100, round(pct))))
