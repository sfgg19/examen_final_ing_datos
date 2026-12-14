from pathlib import Path
import re

import jmespath
import polars as pl
import requests


URL = (
    "https://earthquake.usgs.gov/fdsnws/event/1/query"
    "?format=geojson&starttime=2026-09-01&endtime=2026-09-02"
)
RUTA_SALIDA = Path("data/processed/resumen_sismos.csv")
PATRON_REGION = re.compile(r",\s*([^,]+)$")


def obtener_sismos(url: str) -> dict:
    respuesta = requests.get(url, timeout=15)
    respuesta.raise_for_status()
    return respuesta.json()


def extraer_eventos(datos_crudos: dict) -> list[dict]:
    consulta = (
        "features[?properties.mag >= `2.5`]"
        ".{ubicacion: properties.place, magnitud: properties.mag}"
    )
    eventos = jmespath.search(consulta, datos_crudos)
    return eventos or []


def extraer_region(ubicacion: str) -> str:
    coincidencia = PATRON_REGION.search(ubicacion)
    if coincidencia is not None:
        return coincidencia.group(1).strip()
    return ubicacion.strip()


def construir_resumen(eventos: list[dict]) -> pl.DataFrame:
    registros = [
        {
            "region": extraer_region(evento["ubicacion"]),
            "magnitud": evento["magnitud"],
        }
        for evento in eventos
        if evento.get("ubicacion") is not None
        and evento.get("magnitud") is not None
    ]

    esquema = {
        "region": pl.String,
        "magnitud": pl.Float64,
    }

    df = (
        pl.DataFrame(registros, schema=esquema)
        .drop_nulls()
        .with_columns(
            pl.when(pl.col("magnitud") < 4.0)
            .then(pl.lit("Leve"))
            .when(pl.col("magnitud") < 5.0)
            .then(pl.lit("Moderado"))
            .otherwise(pl.lit("Fuerte"))
            .alias("severidad")
        )
    )

    resumen = (
        df.group_by("region")
        .agg(
            pl.len().alias("cantidad_eventos"),
            pl.col("magnitud").max().alias("magnitud_maxima"),
            pl.col("magnitud").mean().round(2).alias("magnitud_promedio"),
            pl.col("magnitud")
            .filter(pl.col("severidad") == "Fuerte")
            .len()
            .alias("cantidad_fuertes"),
        )
        .sort(["magnitud_maxima", "cantidad_eventos"], descending=[True, True])
    )

    return resumen


def guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None:
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(ruta_salida)


def main() -> None:
    datos_crudos = obtener_sismos(URL)
    eventos = extraer_eventos(datos_crudos)
    resumen = construir_resumen(eventos)
    guardar_csv(resumen, RUTA_SALIDA)
    print(resumen)
    print(f"\nGuardadas {resumen.height} filas en {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
