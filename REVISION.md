# Qué se revisó y qué se corrigió

Resumen de las revisiones de este proyecto. La primera versión es del 4 de noviembre de 2026 y la última revisión, del 22 de diciembre. Las cifras salen de `resultados/`.

## Qué se revisó

- **Totales contra la fuente:** los totales por año de los dos conjuntos de datos son iguales a los que calcula la API de datos.gov.co, en los 7 años.
- **Calidad de los datos:** 17 controles con lo esperado y lo obtenido ([`20_controles_calidad.csv`](resultados/20_controles_calidad.csv)). Los 17 pasan.
- **Cifras del README:** cada cifra clave contra los datos, en español y en inglés (`tests/test_readme.py`).
- **Tablero contra SQL:** 56 de 56 cifras iguales.
- **Copia limpia:** clonar el repo, correr las pruebas y recalcular. `resultados/` sale igual.

## Lo raro de los datos y qué se hizo

| Qué | Cuánto | Qué se hizo |
|---|---|---|
| Tráfico «Especial»: vuelos entre dos países extranjeros | 12.240 filas | Fuera del análisis |
| Filas que no cuadran con sus países: 10 de carga «internacional» que no tocan Colombia y 19 «nacionales» que salen de México | 29 filas | Quedan marcadas y no se cuentan |
| La misma combinación de aerolínea, mes, ruta y tipo de vuelo, dos veces | 73 combinaciones (146 filas, 13.005 pasajeros) | Se dejan: a veces traen cifras distintas y parecen reportes separados. Si se borraran, los totales no cuadrarían con la fuente |
| Pasajeros vacíos, casi todo taxi aéreo con carga | 52 filas | Cuentan como 0 y quedan marcados |
| Países y ciudades escritos de dos formas («PANAMA» y «PANAMÁ», «CALI» y «SANTIAGO DE CALI») | 47 aeropuertos y varios países | Se quitan las tildes y queda un solo nombre |
| Los dos conjuntos no suman lo mismo | Tráfico por Equipo da entre 6,9 % y 11,0 % más pasajeros | No es un error: cuenta también a los que siguen en tránsito. Los pasajeros salen de Origen-Destino y la ocupación, de Equipo |

## Errores que se encontraron y se corrigieron

| Error | Corrección |
|---|---|
| **El pronóstico perdía contra repetir el año anterior** (22-dic). En 2025 fallaba 3,4 % por mes en lo nacional; repetir 2024, 1,9 % | Se compararon tres métodos. Elegir con 2025 solo también era un error: en lo nacional, repetir el año falla más de 10 % en 2023 y 2024. Con los tres años gana el año anterior por lo que creció de enero a junio (4,3 % contra 7,6 %). El pronóstico pasa de 18,2 a 18,4 millones. En lo internacional ese método solo le gana a repetir el año en 2023, así que no se da cifra |
| **«Febrero es el mes más flojo»** (22-dic) no tenía en cuenta que febrero tiene menos días | Se agregó el índice por día. Decir que era mayo también era de más, porque depende de 2023, cuando Viva todavía voló en enero y febrero. Lo que se sostiene es que de febrero a mayo es la parte floja: el mes más bajo cambia según el año |
| **«Las rutas que crecen no pasan por Bogotá»** (22-dic) | En el primer semestre de 2026 crecen las dos: 7,8 % las que no pasan por Bogotá y 5,3 % las que sí |
| **El límite del HHI era el viejo** (22-dic): 2.500 | La guía de Estados Unidos de 2023 lo bajó a 1.800. Con ese límite el mercado ya era muy concentrado en 2022 |
| Un mismo código puede ser dos aeropuertos (IDA es Puerto Inírida e Idaho) y 63 rutas mezclaban nacional e internacional | La clave de cada ruta es ruta y tráfico. Con prueba |
| «Las rutas punto a punto eran las de Viva» era exagerado | Viva llevaba el 31,7 % de esos pasajeros en 2022. El README da la cifra |
| El filtro de año del tablero cortaba las gráficas que comparan años | Ese filtro ya no las toca |

## Qué falta

En el tablero, y para eso hay que abrir Power BI:

- **Página 2:** las etiquetas de abril salen al revés (lo correcto es nacional 92,2 e internacional 90,4) y falta el índice por día.
- **Página 3:** el subtítulo todavía dice «HHI de más de 2.500 = mercado muy concentrado» y debe decir 1.800. El eje del HHI empieza en 2.400, así que el salto se ve más grande de lo que es, y la fila de EasyFly sale cortada. Al corregirlo hay que exportar otra vez la captura y el PDF, y quitar del README la aclaración sobre el límite viejo.
- **Página 5:** la etiqueta «Carga y correo» sale cortada por debajo.

En el análisis, para lo internacional falta un método de pronóstico mejor.
