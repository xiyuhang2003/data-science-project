"""Plot Jinan's weekday and weekend pickup profiles from a complete hourly export."""

import argparse
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter


def read_profiles(source):
    hours = {}
    with source.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            hour = datetime.fromisoformat(row["time"])
            count = int(row["count"])
            if hour != hour.replace(minute=0, second=0, microsecond=0):
                raise ValueError(f"Expected an hourly timestamp, received {hour}.")
            if hour.tzinfo is not None or hour in hours or count < 0:
                raise ValueError(f"Invalid or duplicate local hourly count at {hour}.")
            hours[hour] = count

    days = sorted({hour.date() for hour in hours})
    if len(days) != 7 or (days[-1] - days[0]).days != 6 or len(hours) != 168:
        raise ValueError("The input must cover seven consecutive complete days.")

    totals = Counter()
    day_counts = Counter(day.weekday() < 5 for day in days)
    for hour, count in hours.items():
        totals[hour.weekday() < 5, hour.hour] += count
    profiles = {
        label: [totals[weekday, hour] / day_counts[weekday] for hour in range(24)]
        for label, weekday in (("Weekday", True), ("Weekend", False))
    }
    return days, profiles


def write_figure(target, days, profiles):
    fig, ax = plt.subplots(figsize=(8.6, 4.9), layout="constrained")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce4e7", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    hours = range(24)
    for label, color, linestyle in (
        ("Weekday", "#16676a", "-"),
        ("Weekend", "#ad4c2a", "--"),
    ):
        values = profiles[label]
        ax.plot(hours, values, color=color, linestyle=linestyle, linewidth=2.5, label=label)
        ax.scatter(17, values[17], color=color, s=42, zorder=4)

    ax.axvline(17, color="#b9c8ce", linewidth=0.95, zorder=0)
    ax.annotate(
        "17:00 dip\nCause untested",
        xy=(17, profiles["Weekday"][17]),
        xytext=(14.3, 5_300),
        arrowprops={"arrowstyle": "-", "color": "#40555e", "lw": 1},
        color="#293c45", fontsize=10, ha="center",
    )
    ticks = [0, 3, 6, 9, 12, 15, 17, 21, 23]
    ax.set(
        xlabel="Hour of day (Beijing time)",
        ylabel="Mean trips per day in each hour",
        xticks=ticks,
        xticklabels=[f"{hour:02d}:00" for hour in ticks],
        xlim=(-0.25, 23.25),
        ylim=(0, 14_500),
    )
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=False, loc="upper left", ncols=2)
    start, end = days[0], days[-1]
    ax.set_title(
        f"Jinan taxi trips by hour\n{start:%d}–{end:%d %B %Y}",
        loc="left", color="#253941", fontsize=14, fontweight="bold",
    )
    fig.savefig(target, dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Dated hourly pickup counts with time and count columns")
    parser.add_argument("output", type=Path, help="Output PNG filename")
    args = parser.parse_args()
    days, profiles = read_profiles(args.csv)
    write_figure(args.output, days, profiles)
    for label, values in profiles.items():
        print(f"{label} at 17:00: {values[17]:,.1f} trips per day")


if __name__ == "__main__":
    main()
