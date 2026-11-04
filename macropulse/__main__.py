"""python -m macropulse [--out reports/]  - fetch FRED data and write this week's brief."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .fred import fetch
from .report import build_reading, render
from .series import SERIES


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="macropulse")
    p.add_argument("--out", type=Path, default=Path("reports"))
    args = p.parse_args(argv)

    readings, failed = [], []
    for s in SERIES:
        try:
            r = build_reading(s, fetch(s.fred_id))
        except Exception as exc:  # one bad series shouldn't sink the whole report
            failed.append(f"{s.fred_id}: {exc}")
            continue
        if r:
            readings.append(r)

    if not readings:
        print("No data fetched:\n" + "\n".join(failed), file=sys.stderr)
        return 1

    today = date.today()
    md = render(readings, today)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{today.isoformat()}.md").write_text(md)
    (args.out / "LATEST.md").write_text(md)
    print(md)
    for f in failed:
        print(f"warning: {f}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
