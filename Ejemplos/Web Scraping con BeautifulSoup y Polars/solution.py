from pathlib import Path

from bs4 import BeautifulSoup
import polars as pl
import requests


URL = "https://mrocabado.github.io/web/auto_mpg.html"
OUTPUT_PATH = Path("data/processed/cars_by_region.csv")


def fetch_html(url: str) -> str:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.text


def parse_html(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def extract_cars(soup: BeautifulSoup) -> list[dict]:
    cars: list[dict] = []
    car_blocks = soup.find_all("div", class_="car_block")

    for block in car_blocks:
        name_tag = block.find("span", class_="car_name")
        mpg_tag = block.find("span", class_="mpg")
        from_tag = block.find("span", class_="from")

        if name_tag is None or mpg_tag is None or from_tag is None:
            continue

        name = name_tag.get_text(strip=True)
        mpg_raw = mpg_tag.get_text(strip=True).split(" ")[0]
        from_parts = from_tag.get_text(strip=True).strip("()").split(", ")

        if len(from_parts) != 2:
            continue

        year_raw, region = from_parts[0].strip(), from_parts[1].strip()

        cars.append(
            {
                "name": name,
                "mpg": mpg_raw,
                "year": year_raw,
                "region": region,
            }
        )

    return cars


def build_summary(cars: list[dict]) -> pl.DataFrame:
    df = pl.DataFrame(cars)

    cleaned = (
        df.with_columns(
            pl.col("mpg").cast(pl.Float64, strict=False),
            pl.col("year").cast(pl.Int64, strict=False),
        )
        .drop_nulls(["name", "mpg", "year", "region"])
    )

    summary = (
        cleaned.group_by("region")
        .agg(
            pl.len().alias("model_count"),
            pl.col("mpg").mean().round(2).alias("avg_mpg"),
            pl.col("name")
            .sort_by("mpg", descending=True)
            .first()
            .alias("top_model"),
        )
        .sort("avg_mpg", descending=True)
    )

    return summary


def save_to_csv(df: pl.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(output_path)


def main() -> None:
    html = fetch_html(URL)
    soup = parse_html(html)
    cars = extract_cars(soup)
    summary = build_summary(cars)
    save_to_csv(summary, OUTPUT_PATH)
    print(summary)
    print(f"\nSaved {summary.height} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
