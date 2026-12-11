# SmartCity Data Detective (Activity 2)

Cloud Computing class activity, Arden University Berlin.
Chosen dataset: **1. Air quality sensors**.

## Run it (GitHub Codespaces)

1. Click **Code → Codespaces → Create codespace on main**.
2. The container installs Python and runs Part A automatically.
3. In the terminal:

```bash
python part_a_volume.py
python part_b_simulate.py
```

No extra packages needed, only the Python standard library.

## Part A: how big is it?

1,000 sensors, 1 reading per minute, 200 bytes per reading. Decimal units (1 MB = 10^6 bytes).

| Question | Working | Answer |
|---|---|---|
| 1. Readings per day | 1,000 × 1,440 min | **1,440,000** |
| 2. MB per day | 1,440,000 × 200 B = 288,000,000 B | **288 MB** (274.7 MiB) |
| 3. GB per year | 288 MB × 365 | **≈ 105 GB** (97.9 GiB) |
| 4. One reading every 10 s | 6 readings/min instead of 1 → ×6 | **≈ 631 GB/year** (1.73 GB/day) |

Q4: sampling 6 times as often multiplies the yearly volume by 6. Velocity also goes from 16.7 to 100 readings per second, so the ingestion layer has to handle 6× the throughput. Storage cost and the size of every query grow with it.

## Part B: the 5Vs for air quality sensors

`part_b_simulate.py` generates one hour of data from 20 sensors, adds realistic faults, and measures each V.

| V | How it shows up | From the simulation |
|---|---|---|
| **Volume** | ~105 GB/year at 1/min, ~631 GB/year at 10 s. Small per reading, big over years and once history is kept. | Average JSON payload 212 bytes, close to the slide's 200 |
| **Velocity** | Continuous stream, 16.7 readings/sec citywide. Pollution alerts need near real-time processing. | 100 readings/sec at 10 s sampling |
| **Variety** | Mostly structured (ID, time, GPS, PM2.5, PM10, NO₂, temp, humidity). Different firmware versions and vendors use different field names and units. | 355 readings use an old schema (NO₂ in ppb instead of µg/m³) |
| **Veracity** | Sensors drop offline, drift, give false spikes in high humidity, and lose clock time after resets. | 5.6% of expected readings unusable: lost, 999.9 spikes, nulls, 1970 timestamps |
| **Value** | Health alerts, traffic and low emission zone policy, research on pollution and health. | Every district's mean PM2.5 sits above the WHO 24h guideline of 15 µg/m³ |

## Part C

**Hardest V: Veracity.** Volume and velocity are solved with standard cloud services (object storage, a stream like Kafka or Kinesis). Bad readings are harder. A 999.9 spike is easy to catch, but a sensor that slowly drifts 20% high looks valid. You need calibration against reference stations, outlier rules, and gap filling before anyone can trust a policy decision built on the data.

**Lake or warehouse? Both, in layers (lakehouse).**

- **Data lake** for the raw stream: cheap storage for every reading in its original format, including old schemas and faulty values. You can reprocess history when calibration rules improve.
- **Data warehouse** for the cleaned output: hourly averages per sensor and district, in one schema and one unit, ready for dashboards and SQL.

If forced to pick one: **data lake**, because the data arrives raw, semi-structured and messy, and you don't want to throw anything away before it is cleaned.

## Files

| File | What it does |
|---|---|
| `part_a_volume.py` | Calculates Part A for 1 min and 10 s sampling |
| `part_b_simulate.py` | Simulates sensor data and measures the 5Vs, writes `sample_readings.csv` |
| `.devcontainer/devcontainer.json` | Codespaces setup (Python 3.12) |
