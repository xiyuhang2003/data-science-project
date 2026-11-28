# Jinan taxi GPS analysis

This repository documents Team 03's CISC7204 project, *Urban Traffic Spatiotemporal Feature Extraction and Visualization Based on Taxi GPS Data*. XI YUHANG worked on meeting records and the introductory video and shared lead-development work on cleaning, trip extraction and the dashboard.

## Research question

Where and when did recorded Jinan taxi pickups concentrate between 12 and 18 September 2013, and how did the observed trip profile differ between weekdays and weekends?

## Data and permissions

The team proposal identifies a teaching archive supplied through the EEC teaching-data service. The archive includes vehicle identifiers and individual trajectories. This repository contains the team's aggregate pickup map and 168 dated hourly trip totals. The supplied teaching archive does not specify a public reuse license. For access to the original vehicle-level data, contact the teaching-data provider.

[Dataset source named in the team proposal](https://staticfile.eec-cn.com/dataSet/systemLib/608a355797c6465db0db5b3b76871e60.rar) · [Team 03 upstream project](https://github.com/Zengzr659221/data-science-project/tree/1b50e25f1dc0658a68305396bf1a093cc26e96ff)

## Method and findings

The team processed daily files, checked coordinate labels and duplicate coverage, and used the reported occupancy flag to extract trips. The resulting trip, hotspot, road segment and origin-destination tables supported analysis and visualization.

- Observed pickups cluster along central road corridors. The pickup map uses a logarithmic colour scale.
- At 17:00 Beijing time, the averages are 7,566.6 trips per weekday and 9,512.5 per weekend day. The 16:00–17:00 decreases are 19.24% and 8.69%, respectively. At 21:00 the averages converge to about 13,000 trips per day.
- The dataset covers one week of recorded occupied trips. It provides no observations of unserved demand or driver schedules, so the cause of the afternoon dip remains untested.

![Historical pickup map from Team 03, on a logarithmic scale](images/pickups-by-cell.png)

The pickup map comes from slide 10 of the Team 03 work-in-progress presentation. The time-of-day chart was rebuilt from the team's hourly export after peer review. The new annotation describes the dip and states that its cause is untested.

![Weekday and weekend hourly trip averages with the 17:00 dip marked as cause untested](images/weekday-weekend-trips.png)

## Reproduce the weekday and weekend chart

From the project repository directory, run:

```bash
python -m pip install -r requirements.txt
python plot_weekday_weekend.py data/JN_TIME_O_WEEK.csv images/weekday-weekend-trips.png
```

The input is the 168-row hourly export for 12–18 September 2013 in Beijing time. The script verifies that it covers seven consecutive complete days and divides each hourly total by the number of weekdays (five) or weekend days (two). In a separate local notebook check, all 168 counts matched the quarter-hour export, and the 24 hour-of-day totals matched the team's 1,440,875 trip-level records.

## Reproduce the two analyses from a cleaned trip table

`analyze_trips.py` is a companion script for a normalized pickup table. The team's available trip-level export contains pickup hour, distance and duration. Reproducing the spatial map requires pickup dates and coordinates from a geocoded table.

1. Obtain the cleaned trip table from Team 03's shared project files. Normalize the pickup columns to `pickup_time`, `pickup_lon`, and `pickup_lat`. Use WGS84 decimal degrees and ISO timestamps. Include one row per pickup. Select a complete calendar window represented by the export.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Run the script as shown below. Timestamps without an offset are interpreted as Beijing time. ISO timestamps with offsets are converted to Beijing time. The end date is included.

```bash
python analyze_trips.py trip_table.csv --start 2013-09-12 --end 2013-09-18 --output results
```

The output directory receives an hourly profile CSV and two PNG charts. The script divides hourly counts by the supplied weekday and weekend calendar-day totals, includes zero-count hours, and uses approximate 100-metre grid cells. These results may differ from the team's original figures due to preprocessing and projection choices.
