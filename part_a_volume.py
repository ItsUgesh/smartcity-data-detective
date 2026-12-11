"""Part A: how big is it?

Berlin installs 1,000 air quality sensors. Each sends one reading per minute,
and each reading is about 200 bytes.
"""

SENSORS = 1_000
BYTES_PER_READING = 200
SECONDS_PER_DAY = 24 * 60 * 60
DAYS_PER_YEAR = 365

MB = 1_000_000          # decimal megabyte
GB = 1_000_000_000      # decimal gigabyte
MIB = 1024 ** 2         # binary mebibyte
GIB = 1024 ** 3         # binary gibibyte


def volume(interval_seconds: int) -> dict:
    """Return daily and yearly volume for a given sampling interval."""
    readings_per_day = SENSORS * SECONDS_PER_DAY // interval_seconds
    bytes_per_day = readings_per_day * BYTES_PER_READING
    bytes_per_year = bytes_per_day * DAYS_PER_YEAR
    return {
        "readings_per_day": readings_per_day,
        "mb_per_day": bytes_per_day / MB,
        "gb_per_year": bytes_per_year / GB,
        "mib_per_day": bytes_per_day / MIB,
        "gib_per_year": bytes_per_year / GIB,
        "readings_per_second": SENSORS / interval_seconds,
    }


def show(title: str, v: dict) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    print(f"Readings per day : {v['readings_per_day']:,}")
    print(f"MB per day       : {v['mb_per_day']:,.2f} MB  ({v['mib_per_day']:,.2f} MiB)")
    print(f"GB per year      : {v['gb_per_year']:,.2f} GB  ({v['gib_per_year']:,.2f} GiB)")
    print(f"Readings/second  : {v['readings_per_second']:,.2f}")


if __name__ == "__main__":
    every_minute = volume(60)
    every_10s = volume(10)

    show("Q1-Q3: one reading per minute", every_minute)
    show("Q4: one reading every 10 seconds", every_10s)

    factor = every_10s["gb_per_year"] / every_minute["gb_per_year"]
    print(f"\nQ4 answer: yearly volume grows {factor:.0f}x "
          f"({every_minute['gb_per_year']:.0f} GB -> {every_10s['gb_per_year']:.0f} GB).")
