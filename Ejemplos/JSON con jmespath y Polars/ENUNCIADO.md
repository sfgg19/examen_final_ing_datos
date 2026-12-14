# Enunciado — JSON con jmespath y Polars

A partir de los sismos registrados en la API GeoJSON de la USGS (`https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2026-09-01&endtime=2026-09-02`), extrae los eventos con magnitud mayor o igual a 2.5 junto con su región geográfica y clasifícalos por nivel de severidad (leve, moderado o fuerte). Genera un resumen por región con el total de eventos, magnitud máxima, magnitud promedio y cantidad de sismos fuertes, ordenado de mayor a menor magnitud y exportado a un archivo CSV.
