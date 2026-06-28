# IMD Rainfall Data Processing

Rainfall Statistics Analysis Using IMD Gridded Rainfall Dataset (2015 & 2016)

## Objective

Analyze the IMD High Spatial Resolution (0.25° × 0.25°) Daily Gridded Rainfall NetCDF Dataset for 2015 and 2016 using Python.

The analysis includes:
- Reading NetCDF rainfall files
- Cleaning the dataset (missing values → NaN)
- Computing **overall** statistics
- Computing **daily** statistics
- Computing **monthly** statistics
- Saving the results into CSV files

## How it works

`rainfall_analysis.py` reads a NetCDF rainfall file (auto-detecting the rainfall variable and time dimension), converts missing values to NaN, then computes:

- **Overall statistics** — Mean, Median, Standard Deviation, Variance, Minimum, Maximum, Range, and the 25th/50th/75th/90th/95th percentiles, across the entire year and grid
- **Daily statistics** — one row per day (Mean, Median, Std, Variance, Minimum, Maximum), aggregated across the spatial grid
- **Monthly statistics** — one row per month (Mean, Median, Std, Variance, Minimum, Maximum, Total Rainfall), aggregated across all days in that month and the spatial grid

Since the data is NetCDF (not raw binary `.grd`), day counts and month boundaries — including leap years like 2016 — are read automatically from the file's own date information. No manual day-count or leap-year flag is needed.

## Usage

```python
from rainfall_analysis import run_analysis

result = run_analysis("path/to/your_file.nc", "outputs/2015")
```

This saves `overall_<year>.csv`, `daily_<year>.csv`, and `monthly_<year>.csv` into the given output folder, and returns a dictionary with the dataframes and file paths for further use.

## Data source

IMD (India Meteorological Department) gridded daily rainfall dataset, 0.25° × 0.25° resolution.
