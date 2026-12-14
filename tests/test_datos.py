"""Pruebas unitarias con datos sintéticos, sin dependencia de red."""
import pandas as pd
import pytest
from datos import calcular_resultados, limpiar_panel, seleccionar_anios

PAISES = {"CHL": "Chile", "ARG": "Argentina"}


def muestra():
    return pd.DataFrame([
        {"codigo": c, "anio": a, "variable": v, "valor": x}
        for c, a, r, i in [
            ("CHL", 2020, 20, 4), ("ARG", 2020, 30, 3),
            ("CHL", 2021, 25, 3), ("ARG", 2021, 40, 2),
        ] for v, x in [("renovables", r), ("intensidad", i)]
    ])


def test_claves_y_cobertura():
    panel, perfil, duplicados = limpiar_panel(muestra(), 2020, 2021, PAISES)
    assert len(panel) == 4
    assert perfil["cobertura_pct"].eq(100).all()
    assert duplicados == 0


def test_invalidos_y_ausencias():
    raw = muestra()
    raw.loc[0, "valor"] = 110
    raw = raw.drop(index=1)
    panel, perfil, _ = limpiar_panel(raw, 2020, 2021, PAISES)
    assert perfil["invalidos"].sum() == 1
    assert perfil["ausentes"].sum() == 1
    assert panel[["renovables", "intensidad"]].isna().sum().sum() == 2
    with pytest.raises(ValueError):
        seleccionar_anios(panel, n_paises=2)


def test_duplicados():
    raw = muestra()
    duplicado = raw.iloc[[0]].copy()
    _, _, n = limpiar_panel(pd.concat([raw, duplicado]), 2020, 2021, PAISES)
    assert n == 1
    duplicado["valor"] = 99
    with pytest.raises(ValueError, match="contradictorios"):
        limpiar_panel(pd.concat([raw, duplicado]), 2020, 2021, PAISES)


def test_resultados():
    panel, _, _ = limpiar_panel(muestra(), 2020, 2021, PAISES)
    anios = seleccionar_anios(panel, n_paises=2)
    _, _, r = calcular_resultados(panel, anios)
    assert anios == [2020, 2021]
    assert r["cambio_ren"] == 5
    assert r["cambio_int"] == -25
    assert r["brecha_ren"] == -15
    assert r["referencias"] == ["Argentina"]


def test_nulo_recibido():
    raw = muestra()
    raw.loc[0, "valor"] = None
    _, perfil, _ = limpiar_panel(raw, 2020, 2021, PAISES)
    assert perfil["nulos_recibidos"].sum() == 1
    assert perfil["ausentes"].sum() == 0
