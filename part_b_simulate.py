"""Part B: Air quality sensors, the 5Vs in a small simulation.

Generates one hour of fake readings from 20 sensors, injects the kind of
problems real sensors have, then measures each V on the sample.
"""

import csv
import json
import random
from datetime import datetime, timedelta

random.seed(42)

SENSORS = 20
MINUTES = 60
START = datetime(2026, 12, 11, 8, 0)
DISTRICTS = ["Mitte", "Neukoelln", "Kreuzberg", "Pankow", "Spandau"]


def make_reading(sensor_id: int, ts: datetime) -> dict:
    pm25 = max(0.0, random.gauss(18, 5))
    reading = {
        "sensor_id": f"AQ-{sensor_id:04d}",
        "timestamp": ts.isoformat(),
        "district": DISTRICTS[sensor_id % len(DISTRICTS)],
        "lat": round(52.52 + random.uniform(-0.1, 0.1), 5),
        "lon": round(13.40 + random.uniform(-0.15, 0.15), 5),
        "pm25": round(pm25, 1),
        "pm10": round(pm25 * 1.6, 1),
        "no2": round(max(0.0, random.gauss(30, 8)), 1),
        "temp_c": round(random.gauss(3, 1), 1),
        "humidity": round(random.uniform(70, 95), 1),
        "firmware": "v2.1" if sensor_id % 3 else "v1.8",
    }
    # Variety: old firmware sends NO2 under a different key and unit (ppb)
    if reading["firmware"] == "v1.8":
        reading["no2_ppb"] = round(reading.pop("no2") / 1.88, 1)
    return reading


def inject_problems(r: dict) -> dict | None:
    """Veracity: simulate dropouts, spikes, stuck values and bad timestamps."""
    roll = random.random()
    if roll < 0.03:
        return None                      # sensor offline, reading lost
    if roll < 0.05:
        r["pm25"] = 999.9                # humidity spike / hardware fault
    elif roll < 0.07:
        r["pm25"] = None                 # missing field
    elif roll < 0.08:
        r["timestamp"] = "1970-01-01T00:00:00"  # clock reset
    return r


def generate() -> list[dict]:
    rows = []
    for minute in range(MINUTES):
        ts = START + timedelta(minutes=minute)
        for sid in range(1, SENSORS + 1):
            r = inject_problems(make_reading(sid, ts))
            if r is not None:
                rows.append(r)
    return rows


def analyse(rows: list[dict]) -> None:
    expected = SENSORS * MINUTES
    payload_sizes = [len(json.dumps(r).encode()) for r in rows]
    avg_size = sum(payload_sizes) / len(payload_sizes)

    missing = expected - len(rows)
    spikes = sum(1 for r in rows if r.get("pm25") == 999.9)
    nulls = sum(1 for r in rows if r.get("pm25") is None)
    bad_ts = sum(1 for r in rows if r["timestamp"].startswith("1970"))
    old_schema = sum(1 for r in rows if "no2_ppb" in r)

    clean = [r for r in rows
             if r.get("pm25") not in (None, 999.9)
             and not r["timestamp"].startswith("1970")]
    by_district: dict[str, list[float]] = {}
    for r in clean:
        by_district.setdefault(r["district"], []).append(r["pm25"])

    print("VOLUME")
    print(f"  Readings received : {len(rows):,} of {expected:,} expected")
    print(f"  Avg payload size  : {avg_size:.0f} bytes (slide assumes ~200)")
    print("\nVELOCITY")
    print(f"  {SENSORS} sensors -> {SENSORS / 60:.2f} readings/sec in this sample")
    print("  Full city (1,000 sensors) -> 16.7/sec, 100/sec at 10s sampling")
    print("\nVARIETY")
    print(f"  {old_schema} readings use the old v1.8 schema (no2_ppb instead of no2 in ug/m3)")
    print("\nVERACITY")
    print(f"  Lost readings     : {missing}")
    print(f"  Impossible spikes : {spikes}")
    print(f"  Null PM2.5        : {nulls}")
    print(f"  Bad timestamps    : {bad_ts}")
    bad = missing + spikes + nulls + bad_ts
    print(f"  => {bad / expected:.1%} of expected readings unusable without cleaning")
    print("\nVALUE (mean PM2.5 per district after cleaning, WHO 24h guideline = 15 ug/m3)")
    for d, vals in sorted(by_district.items()):
        mean = sum(vals) / len(vals)
        flag = "ABOVE guideline" if mean > 15 else "ok"
        print(f"  {d:<10} {mean:5.1f}  {flag}")


def save_csv(rows: list[dict], path: str = "sample_readings.csv") -> None:
    fields = sorted({k for r in rows for k in r})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"\nSaved {len(rows):,} rows to {path}")


if __name__ == "__main__":
    data = generate()
    analyse(data)
    save_csv(data)
