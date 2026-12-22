"""Los resultados de las consultas son coherentes entre si y con los datos."""
from __future__ import annotations

import pytest


def test_resumen_anual_suma_nacional_mas_internacional(resultado, con):
    for f in resultado("10"):
        assert f["pasajeros"] == f["pasajeros_nacionales"] + f["pasajeros_internacionales"]
    total = con.execute("select sum(pasajeros) from v_od").fetchone()[0]
    assert sum(f["pasajeros"] for f in resultado("10")) == total


def test_rutas_sin_direccion_suman_los_dos_sentidos(resultado, con):
    top = next(f for f in resultado("11") if f["trafico"] == "Nacional" and f["puesto"] == 1)
    a, b = top["ruta"].split("-")
    ida_y_vuelta = con.execute(
        "select sum(pasajeros) from v_od where anio = 2025 and "
        "((origen = ? and destino = ?) or (origen = ? and destino = ?))", [a, b, b, a]
    ).fetchone()[0]
    assert top["pasajeros_2025"] == ida_y_vuelta


def test_participacion_acumulada_crece(resultado):
    for trafico in ("Nacional", "Internacional"):
        filas = [f for f in resultado("11") if f["trafico"] == trafico]
        acumulada = [f["participacion_acumulada_pct"] for f in filas]
        assert acumulada == sorted(acumulada)
        assert 0 < acumulada[-1] <= 100


def test_indice_de_temporada_promedia_100(resultado):
    # El indice de cada año promedia 100 por construccion
    for trafico in ("Nacional", "Internacional"):
        indices = [f["indice_promedio"] for f in resultado("12") if f["trafico"] == trafico]
        assert len(indices) == 12
        assert sum(indices) / 12 == pytest.approx(100, abs=0.1)


def test_participaciones_de_aerolineas_no_pasan_de_100(resultado):
    por_anio: dict[int, float] = {}
    for f in resultado("13"):
        por_anio[f["anio"]] = por_anio.get(f["anio"], 0) + f["participacion_pct"]
        assert 0 < f["hhi_del_anio"] <= 10_000
    assert all(v <= 100.05 for v in por_anio.values())


def test_ocupacion_entre_0_y_100(resultado):
    for f in resultado("16"):
        assert 0 < f["ocupacion_pct"] <= 100


def test_todos_los_controles_de_calidad_pasan(resultado):
    malos = [f["control"] for f in resultado("20") if f["estado"] != "Pasa"]
    assert not malos, malos


def test_de_febrero_a_mayo_es_la_parte_floja(resultado, con):
    """Lo que dice el punto 4 del README: diciembre arriba, febrero a mayo abajo, y el mas flojo cambia segun el año."""
    for trafico in ("Nacional", "Internacional"):
        filas = {f["mes"]: f for f in resultado("12") if f["trafico"] == trafico}
        for puesto in ("puesto", "puesto_por_dia"):                       # mes completo y por dia
            orden = sorted(filas, key=lambda m: filas[m][puesto])
            assert orden[0] == 12 and set(orden[-4:]) == {2, 3, 4, 5}
            assert {7, 8} <= set(orden[1:4])                              # julio y agosto, segunda temporada
        assert filas[2]["puesto"] == 12
        if trafico == "Nacional":
            por_dia = [filas[m]["indice_por_dia"] for m in (2, 3, 4, 5)]
            assert (min(por_dia), max(por_dia)) == (92.4, 95.3)           # quedan parecidos
        else:
            assert filas[2]["puesto_por_dia"] == 12 and filas[2]["indice_por_dia"] == 86.8

    # Año por año, en lo nacional: un solo año no basta para decir cual es el mas flojo
    por_dia = {(a, m): p for a, m, p in con.execute(
        "select anio, mes, sum(pasajeros) / day(last_day(make_date(anio, mes, 1))) from v_od "
        "where trafico = 'Nacional' and anio between 2022 and 2025 group by anio, mes").fetchall()}
    orden = {a: sorted(range(1, 13), key=lambda m: por_dia[a, m]) for a in range(2022, 2026)}
    assert {a: o[0] for a, o in orden.items()} == {2022: 2, 2023: 4, 2024: 2, 2025: 5}
    assert 11 in orden[2022][:3]                                          # noviembre de 2022 fue flojo


def test_las_rutas_sin_bogota_crecen_mas_rapido_desde_2025(resultado):
    var = {(f["periodo"], f["anio"], f["tipo_ruta"]): f["variacion_pct"] for f in resultado("17")}
    for periodo, anio in (("Año completo", 2025), ("Enero a junio", 2026)):
        assert var[periodo, anio, "Punto a punto"] > var[periodo, anio, "Pasa por Bogota"]
    assert var["Año completo", 2024, "Punto a punto"] < var["Año completo", 2024, "Pasa por Bogota"]  # antes no era asi


def test_el_pronostico_elegido_es_el_de_menor_error_en_tres_anios(resultado):
    """Se elige con los tres años de prueba: con 2025 solo ganaria repetir el año anterior."""
    filas = resultado("19")

    def error(trafico, metodo, *anios):
        e = [abs(f["pronostico"] - f["real"]) / f["real"] for f in filas
             if f["trafico"] == trafico and f["metodo"] == metodo and f["anio"] in anios]
        assert len(e) == 6 * len(anios)
        return sum(e) / len(e)

    igual, crecimiento, indice = "Igual al año anterior", "Año anterior x crecimiento ene-jun", "Indice de temporada"
    assert {f["metodo"] for f in filas} == {igual, crecimiento, indice}
    assert {f["anio"] for f in filas if f["metodo"] == indice} == {2025, 2026}  # no se puede probar en los tres
    for trafico in ("Nacional", "Internacional"):
        elegido = {f["metodo"] for f in filas if f["elegido"] and f["trafico"] == trafico}
        assert elegido == {min((igual, crecimiento), key=lambda m: error(trafico, m, 2023, 2024, 2025))}
        # Lo que cuenta el README: en 2025 la primera version perdio contra repetir el año
        assert error(trafico, igual, 2025) < error(trafico, crecimiento, 2025) < error(trafico, indice, 2025)
        # En que años le gana a repetir el año: en lo internacional, solo en 2023
        gana = [a for a in (2023, 2024, 2025) if error(trafico, crecimiento, a) < error(trafico, igual, a)]
        assert gana == ([2023, 2024] if trafico == "Nacional" else [2023])
