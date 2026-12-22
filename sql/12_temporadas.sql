-- 12_temporadas.sql
-- Pregunta: ¿en que meses se vuela mas?
-- Indice de temporada: pasajeros del mes / promedio mensual de ese año x 100.
-- 100 = un mes normal; 120 = 20 % mas que un mes normal.
-- Se usan 2022 a 2025: 2020 y 2021 estan deformados por la pandemia
-- (de abril a agosto de 2020 casi no hubo vuelos de pasajeros).
-- Ojo: no todos los meses tienen los mismos dias. Diciembre tiene 31 y febrero 28
-- o 29: solo por eso, febrero pierde cerca de un 9 % contra un mes de 31 dias. Por eso
-- tambien va el indice por dia: pasajeros por dia del mes / pasajeros por dia de ese año x 100.

with mensual as (
    select anio, mes, trafico, sum(pasajeros) as pasajeros,
           day(last_day(make_date(anio, mes, 1))) as dias
    from v_od
    where anio between 2022 and 2025
    group by anio, mes, trafico
),
indice as (
    select
        *,
        100.0 * pasajeros / avg(pasajeros) over w as indice,
        100.0 * (pasajeros / dias) / (sum(pasajeros) over w / sum(dias) over w) as indice_dia
    from mensual
    window w as (partition by anio, trafico)
)
select
    mes,
    trafico,
    round(avg(indice), 1)        as indice_promedio,
    round(min(indice), 1)        as indice_minimo,
    round(max(indice), 1)        as indice_maximo,
    -- puesto del mes dentro del año (1 = el mes con mas pasajeros)
    rank() over (partition by trafico order by avg(indice) desc) as puesto,
    -- lo mismo, pero por dia: quita el efecto de los meses mas largos
    round(avg(indice_dia), 1)    as indice_por_dia,
    rank() over (partition by trafico order by avg(indice_dia) desc) as puesto_por_dia
from indice
group by mes, trafico
order by trafico desc, mes;
