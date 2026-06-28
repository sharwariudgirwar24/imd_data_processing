import os
import numpy as np
import pandas as pd
import xarray as xr

RAIN_VAR_CANDIDATES = ["precip", "precipitation", "rain", "rainfall", "tp", "PRECTOT", "RAINFALL", "RF"]
TIME_DIM_CANDIDATES = ["time", "Time", "TIME"]
MISSING_VALUE = -999


def find_var(ds, candidates):
    for c in candidates:
        if c in ds.variables:
            return c
    data_vars = list(ds.data_vars)
    if len(data_vars) == 1:
        return data_vars[0]
    raise ValueError(f"Could not auto-detect rainfall variable. Available: {data_vars}")


def find_dim(ds, candidates):
    for c in candidates:
        if c in ds.dims or c in ds.coords:
            return c
    raise ValueError(f"Could not auto-detect time dimension from {candidates}. Dims: {list(ds.dims)}")


def load_netcdf(filename):
    ds = xr.open_dataset(filename)
    rain_var = find_var(ds, RAIN_VAR_CANDIDATES)
    time_dim = find_dim(ds, TIME_DIM_CANDIDATES)

    da = ds[rain_var]
    data = da.values.astype(np.float32)
    data[data == MISSING_VALUE] = np.nan

    dates = pd.to_datetime(ds[time_dim].values)
    units = da.attrs.get("units", "unknown")

    return data, dates, units, rain_var


def overall_statistics(data):
    rain = data.flatten()
    rain = rain[~np.isnan(rain)]

    stats = {
        "Mean": round(np.mean(rain), 2),
        "Median": round(np.median(rain), 2),
        "Standard Deviation": round(np.std(rain), 2),
        "Variance": round(np.var(rain), 2),
        "Minimum": round(np.min(rain), 2),
        "Maximum": round(np.max(rain), 2),
        "Range": round(np.max(rain) - np.min(rain), 2),
        "25th Percentile": round(np.percentile(rain, 25), 2),
        "50th Percentile": round(np.percentile(rain, 50), 2),
        "75th Percentile": round(np.percentile(rain, 75), 2),
        "90th Percentile": round(np.percentile(rain, 90), 2),
        "95th Percentile": round(np.percentile(rain, 95), 2),
    }
    return pd.DataFrame(stats.items(), columns=["Statistic", "Value"])


def daily_statistics(data, dates):
    return pd.DataFrame({
        "Date": dates,
        "Day": range(1, data.shape[0] + 1),
        "Mean": np.nanmean(data, axis=(1, 2)),
        "Median": np.nanmedian(data, axis=(1, 2)),
        "Std": np.nanstd(data, axis=(1, 2)),
        "Variance": np.nanvar(data, axis=(1, 2)),
        "Minimum": np.nanmin(data, axis=(1, 2)),
        "Maximum": np.nanmax(data, axis=(1, 2)),
    })


def monthly_statistics(data, dates):
    month_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    months = pd.DatetimeIndex(dates).month
    results = []

    for month_num, month_name in enumerate(month_names, start=1):
        mask = months == month_num
        if not mask.any():
            continue
        temp = data[mask]
        results.append({
            "Month": month_name,
            "Mean": round(np.nanmean(temp), 2),
            "Median": round(np.nanmedian(temp), 2),
            "Std": round(np.nanstd(temp), 2),
            "Variance": round(np.nanvar(temp), 2),
            "Minimum": round(np.nanmin(temp), 2),
            "Maximum": round(np.nanmax(temp), 2),
            "Total Rainfall": round(np.nansum(temp), 2),
        })

    return pd.DataFrame(results)


def run_analysis(filename, output_dir, year=None):
    data, dates, units, rain_var = load_netcdf(filename)

    if year is None:
        year = int(pd.Series(dates).dt.year.mode()[0])

    os.makedirs(output_dir, exist_ok=True)

    overall_df = overall_statistics(data)
    daily_df = daily_statistics(data, dates)
    monthly_df = monthly_statistics(data, dates)

    overall_path = os.path.join(output_dir, f"overall_{year}.csv")
    daily_path = os.path.join(output_dir, f"daily_{year}.csv")
    monthly_path = os.path.join(output_dir, f"monthly_{year}.csv")

    overall_df.to_csv(overall_path, index=False)
    daily_df.to_csv(daily_path, index=False)
    monthly_df.to_csv(monthly_path, index=False)

    return {
        "year": year, "rain_var": rain_var, "units": units, "data_shape": data.shape,
        "overall_df": overall_df, "daily_df": daily_df, "monthly_df": monthly_df,
        "output_paths": {"overall": overall_path, "daily": daily_path, "monthly": monthly_path},
    }
