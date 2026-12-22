-- 17_rutas_sin_bogota.sql
-- Pregunta: ¿cuanto depende el pais de Bogota y que pasa con las rutas que no pasan por alla?
-- "Punto a punto" = ruta nacional donde ningun extremo es El Dorado (BOG).

-- Las filas "Enero a junio" comparan el primer semestre de 2026 (lo ultimo que hay)
-- con el mismo semestre de 2025. No se mezclan con los años completos.

with periodos as (
    select 'Año completo' as periodo, * from v_od where anio between 2020 and 2025
    union all
    select 'Enero a junio', * from v_od where anio in (2025, 2026) and mes <= 6
),
anual as (
    select
        periodo,
        anio,
        case when origen = 'BOG' or destino = 'BOG' then 'Pasa por Bogota' else 'Punto a punto' end as tipo_ruta,
        sum(pasajeros) as pasajeros
    from periodos
    where trafico = 'Nacional'
    group by all
)
select
    periodo,
    anio,
    tipo_ruta,
    pasajeros,
    round(100.0 * pasajeros / sum(pasajeros) over (partition by periodo, anio), 1) as participacion_pct,
    round(100.0 * (pasajeros - lag(pasajeros) over w) / lag(pasajeros) over w, 1) as variacion_pct
from anual
window w as (partition by periodo, tipo_ruta order by anio)
order by periodo, anio, tipo_ruta;
