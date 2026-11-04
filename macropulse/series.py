"""The indicators the report covers, all pulled from FRED (St. Louis Fed).

`transform` controls how the headline number is shown:
  level   - latest value as published
  mom     - percent change from the previous observation
  yoy     - percent change from 12 observations back (monthly) / 4 back (quarterly)
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Series:
    fred_id: str
    title: str
    units: str
    transform: str          # level | mom | yoy
    frequency: str          # monthly | quarterly
    section: str
    higher_is: str = "neutral"  # "hotter", "cooler" or "neutral": how to read a rise


SERIES: list[Series] = [
    # Labor
    Series("JTSJOL", "JOLTS job openings", "thousands", "level", "monthly", "Labor", "hotter"),
    Series("JTSQUR", "JOLTS quits rate", "%", "level", "monthly", "Labor", "hotter"),
    Series("UNRATE", "Unemployment rate", "%", "level", "monthly", "Labor", "cooler"),
    # Inflation
    Series("PCEPI", "PCE price index", "% y/y", "yoy", "monthly", "Inflation", "hotter"),
    Series("PCEPILFE", "Core PCE price index", "% y/y", "yoy", "monthly", "Inflation", "hotter"),
    # Growth
    Series("A191RL1Q225SBEA", "Real GDP growth", "% q/q SAAR", "level", "quarterly", "Growth", "hotter"),
    Series("INDPRO", "Industrial production", "% m/m", "mom", "monthly", "Growth", "hotter"),
    # Regional Fed manufacturing surveys (diffusion indexes; above 0 = expansion)
    Series("GACDFSA066MSFRBPHI", "Philadelphia Fed manufacturing: current activity", "index", "level", "monthly", "Regional Fed surveys", "hotter"),
    Series("GACDISA066MSFRBNY", "Empire State manufacturing: general business conditions", "index", "level", "monthly", "Regional Fed surveys", "hotter"),
]
