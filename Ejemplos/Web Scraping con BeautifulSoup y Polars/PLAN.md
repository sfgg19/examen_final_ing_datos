1. Objetivo

Extraer la informacion de los automoviles desde la pagina web Auto MPG,
limpiar sus valores numericos y de texto, calcular un resumen de rendimiento
por region de procedencia y guardar el resultado ordenado en un archivo CSV.


2. Requerimientos

- Descargar el documento web desde la URL indicada.
- Analizar la estructura de la pagina e identificar cada bloque de automovil.
- Extraer por cada vehiculo su nombre, millas por galon como numero decimal,
  anio de fabricacion como numero entero y region de procedencia.
- Descartar registros incompletos o sin rendimiento numerico valido.
- Agrupar los vehiculos por region calculando cantidad de modelos,
  rendimiento promedio redondeado a 2 decimales y nombre del modelo con mayor
  rendimiento en esa region.
- Ordenar el resumen de mayor a menor segun el rendimiento promedio.
- Exportar el resumen a un archivo CSV y mostrarlo por consola.


3. Entradas

URL:
https://mrocabado.github.io/web/auto_mpg.html

Formato:
HTML

Campos relevantes:
- div con clase car_block (contenedor de cada automovil)
- span con clase car_name (nombre del vehiculo)
- span con clase mpg (rendimiento en millas por galon, ej: 18.0 mpg; algunos vienen como - mpg)
- span con clase from (anio y region entre parentesis, ej: (1970, USA))


4. Salida esperada

Archivo:
data/processed/autos_por_region.csv

Columnas:
- region (texto)
- cantidad_modelos (entero)
- mpg_promedio (decimal, redondeado a 2 decimales)
- mejor_modelo (texto)

Orden y reglas:
Ordenado por mpg_promedio descendente, sin valores nulos en region ni rendimiento.


5. Plan de implementacion

1. obtener_html(url: str) -> str
2. parsear_html(html: str) -> BeautifulSoup
3. extraer_autos(sopa: BeautifulSoup) -> list[dict]
4. construir_resumen(autos: list[dict]) -> pl.DataFrame
5. guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None
6. main() -> None
