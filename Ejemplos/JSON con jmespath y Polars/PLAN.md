1. Objetivo

Obtener los sismos recientes desde la API de la USGS, quedarse con los de
magnitud mayor o igual a 2.5, extraer su region geografica, clasificar su
severidad, resumir los datos por region y guardar el resultado ordenado en
un archivo CSV.


2. Requerimientos

- Descargar los datos desde la URL indicada.
- Filtrar solo los eventos cuya magnitud sea mayor o igual a 2.5 y extraer
  su ubicacion y magnitud.
- Obtener la region geografica a partir del texto de ubicacion (lo que viene
  despues de la ultima coma; si no tiene coma, dejar el texto limpio).
- Descartar registros que tengan ubicacion o magnitud vacia.
- Clasificar cada sismo por severidad: Light si es menor a 4.0, Moderate
  entre 4.0 y menor a 5.0, Strong si es mayor o igual a 5.0.
- Agrupar por region calculando cantidad total de eventos, magnitud maxima,
  magnitud promedio redondeada a 2 decimales y cantidad de sismos fuertes.
- Ordenar de mayor a menor por magnitud maxima y luego por cantidad de eventos.
- Exportar el resumen a un archivo CSV y mostrarlo por consola.


3. Entradas

URL:
https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2026-09-01&endtime=2026-09-02

Formato:
JSON (GeoJSON)

Campos relevantes:
- features (lista de eventos)
- properties.mag (magnitud numerica del sismo)
- properties.place (texto de ubicacion, ej: 12 km NNW of Ridgecrest, CA)


4. Salida esperada

Archivo:
data/processed/earthquakes_summary.csv

Columnas:
- region (texto)
- event_count (entero)
- max_magnitude (decimal)
- avg_magnitude (decimal, redondeado a 2 decimales)
- strong_count (entero)

Orden y reglas:
Ordenado por max_magnitude descendente y luego por event_count descendente,
sin valores nulos.


5. Plan de implementacion

1. fetch_earthquakes(url: str) -> dict
2. extract_events(raw_data: dict) -> list[dict]
3. extract_region(place: str) -> str
4. build_summary(events: list[dict]) -> pl.DataFrame
5. save_to_csv(df: pl.DataFrame, output_path: Path) -> None
6. main() -> None
