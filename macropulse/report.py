"""Turn raw series into a short, client-style markdown brief."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from itertools import groupby

from .fred import Observation
from .series import Series

SPARK = "▁▂▃▄▅▆▇█"


@dataclass(frozen=True)
class Reading:
    series: Series
    as_of: date
    value: float
    prior: float | None
    history: list[float]

    @property
    def change(self) -> float | None:
        return None if self.prior is None else self.value - self.prior

    @property
    def signal(self) -> str:
        """Plain-English read of the direction, accounting for whether up is hot or cool."""
        if self.change is None or abs(self.change) < 1e-9 or self.series.higher_is == "neutral":
            return "flat" if self.change is not None and abs(self.change) < 1e-9 else "-"
        up = self.change > 0
        hotter = up if self.series.higher_is == "hotter" else not up
        return "hotter" if hotter else "cooler"


def pct_change(new: float, old: float) -> float:
    return (new / old - 1) * 100


def transform(series: Series, obs: list[Observation]) -> list[Observation]:
    """Apply the series' transform and return a new observation list."""
    if series.transform == "level":
        return obs
    lag = 1 if series.transform == "mom" else (4 if series.frequency == "quarterly" else 12)
    return [(obs[i][0], pct_change(obs[i][1], obs[i - lag][1])) for i in range(lag, len(obs))]


def sparkline(values: list[float]) -> str:
    if not values:
        return ""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    return "".join(SPARK[int((v - lo) / span * (len(SPARK) - 1))] for v in values)


def build_reading(series: Series, obs: list[Observation], history_len: int = 12) -> Reading | None:
    t = transform(series, obs)
    if not t:
        return None
    as_of, value = t[-1]
    prior = t[-2][1] if len(t) > 1 else None
    return Reading(series, as_of, value, prior, [v for _, v in t[-history_len:]])


def fmt(x: float, units: str) -> str:
    if units == "thousands":
        return f"{x:,.0f}k"
    if units.startswith("%"):
        return f"{x:.1f}%"
    return f"{x:,.1f}"


def fmt_change(r: Reading) -> str:
    if r.change is None:
        return "-"
    unit = "pp" if r.series.units.startswith("%") or r.series.units == "%" else ""
    if r.series.units == "thousands":
        return f"{r.change:+,.0f}k"
    return f"{r.change:+.1f}{unit}"


def period(r: Reading) -> str:
    if r.series.frequency == "quarterly":
        return f"Q{(r.as_of.month - 1) // 3 + 1} {r.as_of.year}"
    return f"{r.as_of:%b %Y}"


def headline(readings: list[Reading]) -> str:
    hot = sum(r.signal == "hotter" for r in readings)
    cool = sum(r.signal == "cooler" for r in readings)
    if hot > cool + 1:
        tone = "Data skewed **hotter** on the latest prints"
    elif cool > hot + 1:
        tone = "Data skewed **cooler** on the latest prints"
    else:
        tone = "Data was **mixed** on the latest prints"
    return f"{tone}: {hot} indicators ran hotter, {cool} cooler, out of {len(readings)} tracked."


def render(readings: list[Reading], generated: date) -> str:
    lines = [
        f"# Macro Pulse: week of {generated.isoformat()}",
        "",
        headline(readings),
        "",
        "_Hotter_ means the change points to a stronger economy or more inflation pressure. "
        "_Cooler_ means the opposite. Source: FRED, Federal Reserve Bank of St. Louis.",
        "",
    ]
    for section, group in groupby(readings, key=lambda r: r.series.section):
        lines += [f"## {section}", "", "| Indicator | Latest | As of | Change | Read | Last 12 |",
                  "|---|---:|---|---:|---|---|"]
        for r in group:
            lines.append(
                f"| {r.series.title} | {fmt(r.value, r.series.units)} | {period(r)} | "
                f"{fmt_change(r)} | {r.signal} | `{sparkline(r.history)}` |"
            )
        lines.append("")
    lines += ["---", "Generated automatically by [macro-pulse](../README.md). Not investment advice.", ""]
    return "\n".join(lines)
