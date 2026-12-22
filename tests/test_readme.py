"""Cada cifra clave del README sale de los datos (sql/99_cifras_clave.sql).

Si alguien cambia una consulta o actualiza los datos, esta prueba avisa que
el README quedo con cifras viejas.
"""
from __future__ import annotations

from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent


def formato(valor: float, decimales: int, idioma: str) -> str:
    """32.7 -> '32,7' (es) o '32.7' (en); 2483 -> '2.483' (es) o '2,483' (en).
    Los negativos se escriben sin signo: el texto dice 'cayo 20,4 %'."""
    texto = f"{abs(valor):,.{int(decimales)}f}"  # formato ingles: 2,483.5
    if idioma == "es":
        texto = texto.replace(",", "_").replace(".", ",").replace("_", ".")
    return texto


def cifras(resultado):
    return [(f["clave"], f["valor"], f["decimales"]) for f in resultado("99")]


@pytest.mark.parametrize("archivo,idioma", [("README.md", "es"), ("README.en.md", "en")])
def test_cifras_del_readme_salen_de_los_datos(resultado, archivo, idioma):
    texto = (RAIZ / archivo).read_text(encoding="utf-8")
    faltan = [f"{clave} = {formato(v, d, idioma)}" for clave, v, d in cifras(resultado)
              if formato(v, d, idioma) not in texto]
    assert not faltan, f"{archivo} no tiene estas cifras (o las tiene distintas): {faltan}"


@pytest.mark.parametrize("archivo,idioma,nombres", [
    ("README.md", "es", ("Nacional", "Internacional", "repetir el año anterior", "año anterior por lo que creció")),
    ("README.en.md", "en", ("Domestic", "International", "repeat the previous year", "previous year times growth")),
])
def test_tabla_del_pronostico(resultado, archivo, idioma, nombres):
    """Cada error va en su fila y su columna, no solo en algun lugar del texto."""
    clave = {c: formato(v, d, idioma) + (" %" if idioma == "es" else "%") for c, v, d in cifras(resultado)}
    texto = (RAIZ / archivo).read_text(encoding="utf-8").replace("**", "")
    for trafico, nombre in zip(("nacional", "internacional"), nombres[:2]):
        for metodo, titulo in zip(("igual", "crecimiento"), nombres[2:]):
            celdas = [clave[f"error_{metodo}_{trafico}_{p}_pct"] for p in (2023, 2024, 2025, "promedio")]
            fila = f"| {nombre}: {titulo} | " + " | ".join(celdas) + " |"
            assert fila in texto, f"{archivo} no tiene: {fila}"


def test_formato():
    assert formato(2483.0, 0, "es") == "2.483"
    assert formato(2483.0, 0, "en") == "2,483"
    assert formato(-20.4, 1, "es") == "20,4"
    assert formato(32.7, 1, "en") == "32.7"


def test_conteos_del_readme(request):
    """El README dice cuantas pruebas y cuantas consultas hay. Ya se desfaso dos veces a mano."""
    import re
    import subprocess
    import sys

    salida = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                            cwd=RAIZ, capture_output=True, text=True).stdout
    m = re.search(r"(\d+)/(\d+) tests collected \((\d+) deselected\)", salida)
    assert m, salida[-300:]
    automaticas, a_mano = int(m.group(1)), int(m.group(3))
    consultas = len([p for p in (RAIZ / "sql").glob("*.sql") if 10 <= int(p.name[:2]) < 99])
    esperado = {
        "README.md": [f"{automaticas} pruebas que corren en GitHub Actions", f"y {a_mano} más que se corren a mano",
                      f"{consultas} consultas de análisis"],
        "README.en.md": [f"{automaticas} tests that run on GitHub Actions", f"plus {a_mano} that run on demand",
                         f"{consultas} analysis queries"],
    }
    for archivo, frases in esperado.items():
        texto = (RAIZ / archivo).read_text(encoding="utf-8")
        faltan = [f for f in frases if f not in texto]
        assert not faltan, f"{archivo} no dice: {faltan}"
