"""Regenerate the offline Haldia demonstrator. Python 3.11+, standard library only."""
import csv
import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "openAQ-api-testing/data/samples/cpcb_pm25_loc_3409321_haldia.csv"
Q = timedelta(minutes=15)
H = Q * 4


def load_hours(path):
    rows = {}
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r["time_from_utc"])
            end = datetime.fromisoformat(r["time_to_utc"])
            if (t.utcoffset() != timedelta(0) or end - t != Q or t.minute % 15
                    or t.second or t.microsecond or t in rows or r["station_id"] != "3409321"
                    or r["parameter"] != "pm25" or r["units"] != "µg/m³"):
                raise ValueError(f"Check duplicate, units or interval at {t}")
            value = float(r["value"])
            rows[t] = value if math.isfinite(value) and value >= 0 else None
    start = min(rows).replace(minute=0)
    hours = {}
    while start + H <= max(rows) + Q:
        vals = [rows.get(start + i*Q) for i in range(4)]
        hours[start + H] = mean(vals) if None not in vals else None
        start += H
    return hours


def score(hours, lead):
    targets = [t for t in hours if all(hours.get(t-k*H) is not None for k in (0, lead, 24))]
    if not targets:
        raise ValueError("Insufficient paired targets")
    for lag in sorted({lead, 24}):
        errors = [hours[t-lag*H] - hours[t] for t in targets]
        print(f"lead={lead} lag={lag} n={len(errors)} MAE={mean(map(abs,errors)):.3f} "
              f"RMSE={math.sqrt(mean(e*e for e in errors)):.3f}")
    return targets


def main():
    hours = load_hours(SOURCE)
    print("Complete hours / total slots", sum(v is not None for v in hours.values()), len(hours))
    targets = score(hours, 1)
    for lead in (6, 24):
        score(hours, lead)
    data = dict(t=[t.astimezone(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y · %H:%M")
                   for t in hours], v=list(hours.values()),
                cases=[(t-min(hours))//H for t in targets],
                sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    template = (HERE / "template.html").read_text(encoding="utf8")
    (HERE / "Haldia-Replay.html").write_text(template.replace("/*DATA*/null",json.dumps(data)),
                                             encoding="utf8")


if __name__ == "__main__":
    main()
