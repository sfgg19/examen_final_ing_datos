from pathlib import Path
import re

import jmespath
import polars as pl
import requests


URL = (
    "https://earthquake.usgs.gov/fdsnws/event/1/query"
    "?format=geojson&starttime=2026-09-01&endtime=2026-09-02"
)
OUTPUT_PATH = Path("data/processed/earthquakes_summary.csv")
REGION_PATTERN = re.compile(r",\s*([^,]+)$")


def fetch_earthquakes(url: str) -> dict:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


def extract_events(raw_data: dict) -> list[dict]:
    query = (
        "features[?properties.mag >= `2.5`]"
        ".{place: properties.place, magnitude: properties.mag}"
    )
    events = jmespath.search(query, raw_data)
    return events or []


def extract_region(place: str) -> str:
    match = REGION_PATTERN.search(place)
    if match is not None:
        return match.group(1).strip()
    return place.strip()


def build_summary(events: list[dict]) -> pl.DataFrame:
    records = [
        {
            "region": extract_region(event["place"]),
            "magnitude": event["magnitude"],
        }
        for event in events
        if event.get("place") is not None and event.get("magnitude") is not None
    ]

    schema = {
        "region": pl.String,
        "magnitude": pl.Float64,
    }

    df = (
        pl.DataFrame(records, schema=schema)
        .drop_nulls()
        .with_columns(
            pl.when(pl.col("magnitude") < 4.0)
            .then(pl.lit("Light"))
            .when(pl.col("magnitude") < 5.0)
            .then(pl.lit("Moderate"))
            .otherwise(pl.lit("Strong"))
            .alias("severity")
        )
    )

    summary = (
        df.group_by("region")
        .agg(
            pl.len().alias("event_count"),
            pl.col("magnitude").max().alias("max_magnitude"),
            pl.col("magnitude").mean().round(2).alias("avg_magnitude"),
            pl.col("magnitude")
            .filter(pl.col("severity") == "Strong")
            .len()
            .alias("strong_count"),
        )
        .sort(["max_magnitude", "event_count"], descending=[True, True])
    )

    return summary


def save_to_csv(df: pl.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(output_path)


def main() -> None:
    raw_data = fetch_earthquakes(URL)
    events = extract_events(raw_data)
    summary = build_summary(events)
    save_to_csv(summary, OUTPUT_PATH)
    print(summary)
    print(f"\nSaved {summary.height} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
