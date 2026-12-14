from pathlib import Path

from bs4 import BeautifulSoup
import polars as pl
import requests


URL = "https://mrocabado.github.io/web/auto_mpg.html"
RUTA_SALIDA = Path("data/processed/autos_por_region.csv")


def obtener_html(url: str) -> str:
    respuesta = requests.get(url, timeout=15)
    respuesta.raise_for_status()
    return respuesta.text


def parsear_html(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def extraer_autos(sopa: BeautifulSoup) -> list[dict]:
    autos: list[dict] = []
    bloques_auto = sopa.find_all("div", class_="car_block")

    for bloque in bloques_auto:
        etiqueta_nombre = bloque.find("span", class_="car_name")
        etiqueta_mpg = bloque.find("span", class_="mpg")
        etiqueta_origen = bloque.find("span", class_="from")

        if (
            etiqueta_nombre is None
            or etiqueta_mpg is None
            or etiqueta_origen is None
        ):
            continue

        nombre = etiqueta_nombre.get_text(strip=True)
        mpg_texto = etiqueta_mpg.get_text(strip=True).split(" ")[0]
        partes_origen = (
            etiqueta_origen.get_text(strip=True).strip("()").split(", ")
        )

        if len(partes_origen) != 2:
            continue

        anio_texto = partes_origen[0].strip()
        region = partes_origen[1].strip()

        autos.append(
            {
                "nombre": nombre,
                "mpg": mpg_texto,
                "anio": anio_texto,
                "region": region,
            }
        )

    return autos


def construir_resumen(autos: list[dict]) -> pl.DataFrame:
    df = pl.DataFrame(autos)

    limpios = (
        df.with_columns(
            pl.col("mpg").cast(pl.Float64, strict=False),
            pl.col("anio").cast(pl.Int64, strict=False),
        )
        .drop_nulls(["nombre", "mpg", "anio", "region"])
    )

    resumen = (
        limpios.group_by("region")
        .agg(
            pl.len().alias("cantidad_modelos"),
            pl.col("mpg").mean().round(2).alias("mpg_promedio"),
            pl.col("nombre")
            .sort_by("mpg", descending=True)
            .first()
            .alias("mejor_modelo"),
        )
        .sort("mpg_promedio", descending=True)
    )

    return resumen


def guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None:
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(ruta_salida)


def main() -> None:
    html = obtener_html(URL)
    sopa = parsear_html(html)
    autos = extraer_autos(sopa)
    resumen = construir_resumen(autos)
    guardar_csv(resumen, RUTA_SALIDA)
    print(resumen)
    print(f"\nGuardadas {resumen.height} filas en {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
