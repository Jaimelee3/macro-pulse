"""Tiny FRED client: official API with a free key, or the keyless CSV endpoint for local runs."""
from __future__ import annotations

import csv
import io
import json
import os
import time
import urllib.request
from datetime import date

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
FRED_API = "https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}&file_type=json"
USER_AGENT = "macro-pulse/0.1 (portfolio project)"

Observation = tuple[date, float]


def parse_csv(text: str) -> list[Observation]:
    """Parse FRED's two-column CSV. Missing values come through as '.', so we skip them."""
    rows = list(csv.reader(io.StringIO(text)))
    out: list[Observation] = []
    for row in rows[1:]:
        if len(row) < 2 or row[1] in {".", ""}:
            continue
        out.append((date.fromisoformat(row[0]), float(row[1])))
    return out


def parse_api_json(text: str) -> list[Observation]:
    """Parse the official FRED API's observations response."""
    out: list[Observation] = []
    for o in json.loads(text)["observations"]:
        if o["value"] in {".", ""}:
            continue
        out.append((date.fromisoformat(o["date"]), float(o["value"])))
    return out


def _get(url: str, timeout: float) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def fetch(series_id: str, timeout: float = 30, retries: int = 2) -> list[Observation]:
    """Use the official FRED API when FRED_API_KEY is set (reliable from cloud
    runners such as GitHub Actions); otherwise fall back to the keyless CSV endpoint."""
    key = os.environ.get("FRED_API_KEY")
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            if key:
                return parse_api_json(_get(FRED_API.format(sid=series_id, key=key), timeout))
            return parse_csv(_get(FRED_CSV.format(sid=series_id), timeout))
        except Exception as exc:  # network hiccup: back off and retry
            last_exc = exc
            time.sleep(2 * (attempt + 1))
    raise last_exc  # type: ignore[misc]
