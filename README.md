# macro-pulse

[![CI](https://github.com/Jaimelee3/macro-pulse/actions/workflows/ci.yml/badge.svg)](https://github.com/Jaimelee3/macro-pulse/actions/workflows/ci.yml)
[![Weekly report](https://github.com/Jaimelee3/macro-pulse/actions/workflows/weekly-report.yml/badge.svg)](https://github.com/Jaimelee3/macro-pulse/actions/workflows/weekly-report.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**A macro data brief that writes itself every Monday.**

At my market analyst internship I wrote short notes on each major data release: JOLTS, PCE, GDP, ISM and the regional Fed manufacturing surveys. This repo automates the first draft of those notes. It pulls the latest prints from FRED, applies the right transform to each series (level, m/m, y/y), labels each change *hotter* or *cooler*, and commits a markdown brief to [`reports/`](reports/).

**👉 [Read the latest report](reports/LATEST.md)**

## What it tracks

| Section | Series | Shown as |
|---|---|---|
| Labor | JOLTS openings, JOLTS quits rate, unemployment rate | level |
| Inflation | PCE and core PCE price index | % y/y |
| Growth | Real GDP, industrial production | % q/q SAAR, % m/m |
| Regional Fed surveys | Philly Fed and Empire State manufacturing | diffusion index |

You can add a series with one line in [`macropulse/series.py`](macropulse/series.py). Each series records whether a rise means *hotter* or *cooler*, so a higher unemployment rate is read correctly as cooling.

## Sample output

```text
Data skewed hotter on the latest prints: 7 indicators ran hotter, 2 cooler, out of 9 tracked.

| Indicator           | Latest | As of    | Change | Read   | Last 12      |
| JOLTS job openings  | 7,523k | Sep 2026 | +333k  | hotter | ▅▃▁▅▃▃█▇▅▆▅▇ |
| Core PCE price index| 3.1%   | Sep 2026 | +0.1pp | hotter | ▁▁▃▄▄▇▆█▆▅▆▇ |
| Real GDP growth     | 3.4%   | Q3 2026  | +1.2pp | hotter | ▇▃▇▆▅▁█▇▁▅▄▆ |
```

## Run it

Standard library only. Locally it works without a key, using FRED's public CSV endpoint. The scheduled Action uses the official FRED API, because the CSV endpoint times out from cloud runners. It reads a free key from the `FRED_API_KEY` repo secret.

```bash
python -m macropulse --out reports
python -m unittest discover -s tests -v
```

## How the automation works

```
GitHub Actions (cron: Mondays 9am ET)
  └─ python -m macropulse
       ├─ fred.py     fetch CSV per series, skip missing "." values
       ├─ report.py   transform → latest vs prior → hotter/cooler → sparkline
       └─ writes reports/YYYY-MM-DD.md + reports/LATEST.md
  └─ commit + push if anything changed
```

If one series fails to download, the rest of the report still builds. The failure shows up as a warning in the Action log.

## Ideas for later

- [ ] Compare against consensus estimates so the brief shows beats and misses, not just direction
- [ ] Post the brief to a Slack or Discord webhook
- [ ] Add ISM PMI once I find a free source with a clean license

## License

MIT. Data © Federal Reserve Bank of St. Louis (FRED). This is not investment advice.
