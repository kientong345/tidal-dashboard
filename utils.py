import requests
import ephem
import pandas as pd
from typing import Optional


# Default values
DEFAULT_STATION_ID = "8518750"  # The Battery, New York
DEFAULT_BEGIN_DATE = "20240101"
DEFAULT_END_DATE = "20240401"

# Available NOAA tidal stations
STATIONS = {
    "8518750": "The Battery, New York",
    "9414290": "San Francisco, California",
    "8443970": "Boston, Massachusetts",
    "8723214": "Virginia Key, Florida",
    "9410660": "Los Angeles, California",
    "8574680": "Baltimore, Maryland",
    "8545240": "Philadelphia, Pennsylvania",
    "8726520": "St. Petersburg, Florida",
    "8461490": "New London, Connecticut",
    "8658120": "Wilmington, North Carolina",
}


def fetch_tidal_dataset(
    begin_date: str = DEFAULT_BEGIN_DATE,
    ending_date: str = DEFAULT_END_DATE,
    station_id: str = DEFAULT_STATION_ID,
) -> Optional[pd.DataFrame]:
    """Fetch hourly tidal water level data from the NOAA Tides & Currents API.

    Args:
        begin_date: Start date in YYYYMMDD format.
        ending_date: End date in YYYYMMDD format.
        station_id: NOAA station ID.

    Returns:
        DataFrame with 'datetime', 'date', and 'water_level' columns, or None on error.
    """

    TIDAL_DATA_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"

    req_params = {
        "begin_date": begin_date,  # starting date (%Y%m%d)
        "end_date": ending_date,  # ending date (%Y%m%d)
        "station": station_id,  # station ID
        "product": "hourly_height",  # hourly data
        "datum": "MLLW",  # standard reference
        "time_zone": "gmt",  # gmt timezone
        "units": "metric",  # metric system
        "format": "json",  # return in json
    }

    response = requests.get(TIDAL_DATA_URL, params=req_params)
    data = response.json()

    if "error" in data:
        print("api error: ", data["error"])
        return None

    df = pd.DataFrame(data["data"])
    df = df[["t", "v"]]
    df.rename(columns={"t": "datetime", "v": "water_level"}, inplace=True)
    df["datetime"] = pd.to_datetime(df["datetime"])
    df["water_level"] = df["water_level"].astype(float)
    df["date"] = df["datetime"].dt.date

    return df


def fetch_moon_dataset(
    begin_date: str = DEFAULT_BEGIN_DATE,
    ending_date: str = DEFAULT_END_DATE,
) -> Optional[pd.DataFrame]:
    """Compute daily moon illumination using the ephem library.

    Args:
        begin_date: Start date in YYYYMMDD format.
        ending_date: End date in YYYYMMDD format.

    Returns:
        DataFrame with 'datetime', 'date', and 'moon_illumination' (0-1) columns.
    """

    moon = ephem.Moon()
    observer = ephem.Observer()

    start = pd.to_datetime(begin_date)
    end = pd.to_datetime(ending_date)
    date_range = pd.date_range(start=start, end=end, freq="D")

    illumination_list = []
    for dt in date_range:
        observer.date = dt.strftime("%Y/%m/%d")
        moon.compute(observer)
        illumination_list.append(moon.phase / 100.0)  # normalize to 0-1

    df = pd.DataFrame(
        {
            "datetime": date_range,
            "moon_illumination": illumination_list,
        }
    )
    df["date"] = df["datetime"].dt.date

    return df


def fetch_today_water_level(
    station_id: str = DEFAULT_STATION_ID,
) -> Optional[dict]:
    """Fetch today's tidal data including high/low tide times and water levels.

    Uses NOAA's 'predictions' product with hi/lo interval for exact
    peak/trough times, plus hourly observed data for the full curve.

    Args:
        station_id: NOAA station ID.

    Returns:
        A dict with:
            - 'hourly': DataFrame with columns ['datetime', 'water_level'] (observed hourly)
            - 'highs': list of dicts [{'time': datetime, 'water_level': float}, ...]
            - 'lows':  list of dicts [{'time': datetime, 'water_level': float}, ...]
            - 'current': float — the most recent observed water level
        Returns None on API error.
    """

    today = pd.Timestamp.now().strftime("%Y%m%d")

    # 1) Hourly observed data
    hourly_df = fetch_tidal_dataset(today, today, station_id)

    # 2) Hi/Lo predictions for exact peak/trough times
    TIDAL_DATA_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
    hilo_params = {
        "begin_date": today,
        "end_date": today,
        "station": station_id,
        "product": "predictions",
        "datum": "MLLW",
        "interval": "hilo",
        "time_zone": "gmt",
        "units": "metric",
        "format": "json",
    }

    try:
        response = requests.get(TIDAL_DATA_URL, params=hilo_params)
        hilo_data = response.json()
    except Exception as e:
        print(f"hilo fetch error: {e}")
        hilo_data = {}

    highs = []
    lows = []

    if "predictions" in hilo_data:
        for entry in hilo_data["predictions"]:
            record = {
                "time": pd.to_datetime(entry["t"]),
                "water_level": float(entry["v"]),
            }
            if entry.get("type") == "H":
                highs.append(record)
            elif entry.get("type") == "L":
                lows.append(record)

    # Current water level = last available hourly observation
    current = None
    if hourly_df is not None and not hourly_df.empty:
        current = hourly_df["water_level"].iloc[-1]

    return {
        "hourly": hourly_df,
        "highs": highs,
        "lows": lows,
        "current": current,
    }
