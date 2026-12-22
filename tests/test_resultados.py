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


def test_por_dia_febrero_no_es_el_mes_mas_flojo(resultado):
    """El README dice que en lo nacional febrero sale ultimo solo porque tiene menos dias."""
    filas = {f["mes"]: f for f in resultado("12") if f["trafico"] == "Nacional"}
    assert filas[12]["puesto"] == 1 and filas[2]["puesto"] == 12          # mes completo
    por_dia = sorted(filas, key=lambda m: filas[m]["puesto_por_dia"])
    assert por_dia[:4] == [12, 11, 7, 8]                                  # diciembre, noviembre, julio y agosto
    assert por_dia[-1] == 5 and filas[2]["puesto_por_dia"] < 12           # mayo


def test_las_rutas_sin_bogota_crecen_mas_rapido_desde_2025(resultado):
    var = {(f["periodo"], f["anio"], f["tipo_ruta"]): f["variacion_pct"] for f in resultado("17")}
    for periodo, anio in (("Año completo", 2025), ("Enero a junio", 2026)):
        assert var[periodo, anio, "Punto a punto"] > var[periodo, anio, "Pasa por Bogota"]
    assert var["Año completo", 2024, "Punto a punto"] < var["Año completo", 2024, "Pasa por Bogota"]  # antes no era asi


def test_el_pronostico_elegido_es_el_de_menor_error_en_2025(resultado):
    filas = resultado("19")

    def error(trafico, anio, metodo):
        e = [abs(f["pronostico"] - f["real"]) / f["real"] for f in filas
             if (f["trafico"], f["anio"], f["metodo"]) == (trafico, anio, metodo)]
        assert len(e) == 6
        return sum(e) / 6

    metodos = {f["metodo"] for f in filas}
    assert len(metodos) == 3
    for trafico in ("Nacional", "Internacional"):
        elegido = {f["metodo"] for f in filas if f["elegido"] and f["trafico"] == trafico}
        assert elegido == {min(metodos, key=lambda m: error(trafico, 2025, m))}
    # Lo que el README advierte: con un solo año no basta. En 2023 y 2024 gano otro metodo en lo
    # nacional, y en lo internacional los dos fallaron mas de 10 % en 2024.
    igual, crecimiento = "Igual al año anterior", "Año anterior x crecimiento ene-jun"
    assert all(error("Nacional", a, crecimiento) < error("Nacional", a, igual) for a in (2023, 2024))
    assert all(error("Internacional", 2024, m) > 0.10 for m in (igual, crecimiento))
