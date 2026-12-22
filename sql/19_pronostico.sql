-- 19_pronostico.sql
-- Pregunta: ¿cuantos pasajeros se pueden esperar de julio a diciembre?
-- Se comparan tres metodos, del mas simple al menos simple:
--   1. Igual al año anterior: cada mes se repite tal cual. Es la vara minima:
--      si un metodo no le gana a esto, no sirve.
--   2. Año anterior x crecimiento: lo mismo, multiplicado por lo que crecio
--      enero a junio contra enero a junio del año anterior.
--   3. Indice de temporada (la primera version de este archivo):
--        indice de cada mes con los 3 años completos anteriores;
--        nivel = pasajeros reales ene-jun / suma de los indices de ene-jun;
--        pronostico = nivel x indice del mes.
-- Primero se prueban con años que ya pasaron, como si no se supiera el resultado:
-- los tres con 2025, y el 1 y el 2 tambien con 2023 y 2024 (el 3 no se puede: sus
-- 3 años de base caerian en 2020 y 2021, deformados por la pandemia).
-- elegido = el menor error promedio por mes en los tres años de prueba, por tipo de
-- trafico, entre los metodos que se pueden probar en los tres (el 1 y el 2).
-- Con 2025 solo ganaba el 1 por muy poco; en 2023 y 2024 el 1 falla mucho mas en lo nacional.

create or replace table pronostico as
with mensual as (
    select anio, mes, trafico, sum(pasajeros) as pasajeros
    from v_od
    group by all
),
-- Metodos 1 y 2: el año anterior y cuanto crecio enero a junio
crecimiento as (
    select a.anio as objetivo, a.trafico, sum(a.pasajeros) / sum(b.pasajeros) as factor
    from mensual a
    join mensual b on b.anio = a.anio - 1 and b.mes = a.mes and b.trafico = a.trafico
    where a.mes <= 6 and a.anio between 2023 and 2026
    group by all
),
simples as (
    select c.objetivo, m.mes, m.trafico, m.pasajeros as igual, m.pasajeros * c.factor as con_crecimiento
    from crecimiento c
    join mensual m on m.anio = c.objetivo - 1 and m.trafico = c.trafico
    where m.mes >= 7
),
-- Metodo 3: indice de temporada de los 3 años anteriores
indice as (
    select *, pasajeros / avg(pasajeros) over (partition by anio, trafico) as idx
    from mensual
    where anio between 2022 and 2025
),
indice_caso as (
    select c.objetivo, i.mes, i.trafico, avg(i.idx) as idx
    from (values (2025), (2026)) c(objetivo)
    join indice i on i.anio between c.objetivo - 3 and c.objetivo - 1
    group by all
),
nivel as (
    select ic.objetivo, ic.trafico,
           sum(m.pasajeros) / sum(ic.idx) as nivel
    from indice_caso ic
    join mensual m on m.anio = ic.objetivo and m.mes = ic.mes and m.trafico = ic.trafico
    where ic.mes <= 6
    group by all
),
todos as (
    select 'Igual al año anterior' as metodo, objetivo, mes, trafico, igual as valor from simples
    union all
    select 'Año anterior x crecimiento ene-jun', objetivo, mes, trafico, con_crecimiento from simples
    union all
    select 'Indice de temporada', ic.objetivo, ic.mes, ic.trafico, n.nivel * ic.idx
    from indice_caso ic
    join nivel n using (objetivo, trafico)
    where ic.mes >= 7
),
con_real as (
    select t.*, m.pasajeros as real,
           100.0 * (t.valor - m.pasajeros) / m.pasajeros as error
    from todos t
    left join mensual m on m.anio = t.objetivo and m.mes = t.mes and m.trafico = t.trafico
),
prueba as (
    select trafico, metodo, count(distinct objetivo) as anios, avg(abs(error)) as error_promedio
    from con_real
    where objetivo between 2023 and 2025
    group by trafico, metodo
),
ganador as (
    select trafico, arg_min(metodo, error_promedio) as metodo
    from prueba
    where anios = 3
    group by trafico
)
select
    case when r.objetivo = 2026 then 'Pronostico 2026' else 'Prueba con ' || r.objetivo end as tipo,
    r.objetivo              as anio,
    r.mes,
    r.trafico,
    r.metodo,
    r.metodo = g.metodo     as elegido,
    round(r.valor)          as pronostico,
    r.real,
    round(r.error, 1)       as error_pct
from con_real r
join ganador g using (trafico);

select * from pronostico
order by anio, trafico desc, metodo, mes;
