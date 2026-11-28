# Jinan taxi GPS analysis

This local portfolio package documents Team 03's CISC7204 project, *Urban Traffic Spatiotemporal Feature Extraction and Visualization Based on Taxi GPS Data*. XI YUHANG worked on meeting records and the introductory video and shared lead-development work on cleaning, trip extraction and the dashboard.

## Research question

Where and when did recorded Jinan taxi pickups concentrate between 12 and 18 September 2013, and how did the observed trip profile differ between weekdays and weekends?

## Data and permissions

The team proposal identifies a teaching archive supplied through the EEC teaching-data service. It describes about 243 million GPS fixes from approximately 7,400 vehicles over seven consecutive days. The archive includes vehicle identifiers and individual trajectories. This package contains only aggregate charts from the team presentation. Confirm the provider's usage terms and the team's permission before publishing the derived images or any team material.

[Dataset source named in the team proposal](https://staticfile.eec-cn.com/dataSet/systemLib/608a355797c6465db0db5b3b76871e60.rar)

## Method and findings

The team processed daily files, checked coordinate labels and duplicate coverage, and used the reported occupancy flag to extract trips. The resulting trip, hotspot, road segment and origin-destination tables supported analysis and visualization.

- Observed pickups cluster along central road corridors. The pickup map uses a logarithmic colour scale.
- The weekday profile shows a stronger dip near 17:00 than the weekend profile. Shift changes are a possible explanation. The comparison alone cannot distinguish reduced taxi supply from reduced demand.
- This one-week dataset describes observed taxi trips. It does not include unserved demand or establish that patterns hold in other weeks.

The two images in `images/` are extracted from slide 10 of the Team 03 work-in-progress presentation. They are original team figures.

## Reproduce the two analyses from a cleaned trip table

`analyze_trips.py` is a companion script prepared for this portfolio. It reproduces the analysis types from a normalized pickup table. The original team preprocessing pipeline and trip export are not included in this local package, and the figures above came from the team presentation. A run on the actual team export remains to be verified.

1. Obtain the cleaned trip table from Team 03's shared project files. Normalize the pickup columns to `pickup_time`, `pickup_lon`, and `pickup_lat`. Use WGS84 decimal degrees and ISO timestamps. Include one row per pickup. Select a complete calendar window represented by the export.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Run the script as shown below. Timestamps without an offset are interpreted as Beijing time. ISO timestamps with offsets are converted to Beijing time. The end date is included.

```bash
python analyze_trips.py trip_table.csv --start 2013-09-12 --end 2013-09-18 --output results
```

The output directory receives an hourly profile CSV and two PNG charts. The script divides hourly counts by the supplied weekday and weekend calendar-day totals, includes zero-count hours, and uses approximate 100-metre grid cells. These results may differ from the team's original figures due to preprocessing and projection choices.
