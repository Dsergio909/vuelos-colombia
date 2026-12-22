# vuelos-colombia

Rutas, temporadas y aerolíneas de Colombia con datos abiertos de Aerocivil: SQL (DuckDB), Power Query y un tablero en Power BI.

## Cómo se corre
```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python scripts\correr_sql.py      # vuelve a calcular resultados/
.venv\Scripts\python powerbi\generar_tablero.py  # arma el tablero (.pbip)
```

## Cómo se prueba
```
.venv\Scripts\python -m pytest                 # pruebas automáticas
.venv\Scripts\python -m pytest -m en_linea     # contra la API en vivo (necesita internet)
```
Las cifras del README salen de `resultados/99_cifras_clave.csv`. Si cambia el SQL, corre `correr_sql.py` y actualiza los dos README: las pruebas fallan si una cifra o un conteo no coincide.

## Qué no tocar
- `datos/fuente/` es la copia fija de Aerocivil (CC BY-SA 4.0, con atribución; ver `datos/LICENSE.md`). `datos/crudos/` no se sube.
- Después de cambiar el tablero, compara sus cifras con el SQL.
