"""Tiny FRED client. Uses the public fredgraph CSV endpoint, so no API key is needed."""
from __future__ import annotations

import csv
import io
import urllib.request
from datetime import date

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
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


def fetch(series_id: str, timeout: float = 30) -> list[Observation]:
    req = urllib.request.Request(FRED_CSV.format(sid=series_id), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return parse_csv(resp.read().decode("utf-8"))
