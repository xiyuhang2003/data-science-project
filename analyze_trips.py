"""Recreate aggregate pickup plots from a normalized Team 03 trip export."""

import argparse
import csv
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from math import cos, floor, radians
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

BEIJING = timezone(timedelta(hours=8))
GRID_METRES = 100
LAT_METRES_PER_DEGREE = 111_195
LON_METRES_PER_DEGREE = LAT_METRES_PER_DEGREE * cos(radians(36.67))
FIELDS = {"pickup_time", "pickup_lon", "pickup_lat"}


def day_type(day):
    return "Weekday" if day.weekday() < 5 else "Weekend"


def local_timestamp(value):
    ts = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return ts.astimezone(BEIJING) if ts.tzinfo is not None else ts.replace(tzinfo=BEIJING)


def read_counts(source, start, end):
    counts = Counter()
    cells = Counter()
    with source.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain pickup_time, pickup_lon, and pickup_lat.")
        for row in reader:
            try:
                timestamp = local_timestamp(row["pickup_time"])
                lon = float(row["pickup_lon"])
                lat = float(row["pickup_lat"])
                if not (116 <= lon <= 118 and 35 <= lat <= 38):
                    raise ValueError("Coordinates must be decimal degrees in the Jinan region.")
            except (ValueError, AttributeError, TypeError) as exc:
                raise ValueError(f"Invalid CSV record at line {reader.line_num}: {exc}") from exc
            if start <= timestamp.date() <= end:
                counts[day_type(timestamp.date()), timestamp.hour] += 1
                cells[floor((lon - 117) * LON_METRES_PER_DEGREE / GRID_METRES),
                      floor((lat - 36.67) * LAT_METRES_PER_DEGREE / GRID_METRES)] += 1
    if not cells:
        raise ValueError("No pickups fall within the requested dates.")
    return counts, cells


def write_profile(out, counts, denominators):
    hours = range(24)
    groups = ("Weekday", "Weekend")
    profiles = {group: [counts[group, h] / denominators[group] for h in hours] for group in groups}
    with (out / "hourly_profile.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("hour_beijing", "weekday_mean", "weekend_mean"))
        writer.writerows((h, profiles["Weekday"][h], profiles["Weekend"][h]) for h in hours)
    fig, ax = plt.subplots(figsize=(9.5, 4.5), layout="constrained")
    ax.plot(hours, profiles["Weekday"], marker="o", label="Weekday")
    ax.plot(hours, profiles["Weekend"], marker="s", label="Weekend")
    ax.set(title="Jinan taxi pickups by hour", xlabel="Hour of day (Beijing time)", ylabel="Average pickups per day")
    ax.set_xticks(list(range(0, 24, 2)))
    ax.legend()
    ax.grid(alpha=0.25)
    fig.savefig(out / "weekday_weekend.png", dpi=160)
    plt.close(fig)


def write_density(out, cells):
    x = [117 + (i + 0.5) * GRID_METRES / LON_METRES_PER_DEGREE for i, _ in cells]
    y = [36.67 + (j + 0.5) * GRID_METRES / LAT_METRES_PER_DEGREE for _, j in cells]
    fig, ax = plt.subplots(figsize=(8.5, 6), layout="constrained")
    points = ax.scatter(x, y, c=list(cells.values()), s=10, marker="s", cmap="inferno",
                        norm=LogNorm(vmin=1, vmax=max(2, max(cells.values()))))
    ax.set(title="Jinan pickups by approximate 100 m grid cell", xlabel="Longitude (degrees)", ylabel="Latitude (degrees)")
    ax.set_aspect(LAT_METRES_PER_DEGREE / LON_METRES_PER_DEGREE, adjustable="datalim")
    fig.colorbar(points, ax=ax, label="Pickups per cell (log scale)")
    fig.savefig(out / "pickup_grid.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Normalized CSV with one row per pickup")
    parser.add_argument("--start", required=True, type=date.fromisoformat)
    parser.add_argument("--end", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    days = (args.end - args.start).days + 1
    if days <= 0:
        parser.error("--end must not precede --start")
    denominators = Counter(day_type(args.start + timedelta(days=i)) for i in range(days))
    if not denominators["Weekday"] or not denominators["Weekend"]:
        parser.error("The comparison window must include a weekday and a weekend day")
    try:
        counts, cells = read_counts(args.csv, args.start, args.end)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    args.output.mkdir(exist_ok=True, parents=True)
    write_profile(args.output, counts, denominators)
    write_density(args.output, cells)
    print(f"Analyzed {sum(counts.values()):,} pickups across {days} calendar days.")


if __name__ == "__main__":
    main()
