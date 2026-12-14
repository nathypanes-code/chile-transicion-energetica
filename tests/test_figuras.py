"""Pruebas de las figuras con datos sintéticos, sin red."""
from datos import calcular_resultados, limpiar_panel, seleccionar_anios
from figuras import generar_figuras
from test_datos import PAISES, muestra


def test_figuras_generadas(tmp_path):
    panel, _, _ = limpiar_panel(muestra(), 2020, 2021, PAISES)
    anios = seleccionar_anios(panel, n_paises=2)
    corte, cambios, r = calcular_resultados(panel, anios)
    figuras = generar_figuras(panel, corte, cambios, anios, r, tmp_path)
    assert len(figuras) == 4
    for f in figuras:
        assert (tmp_path / f["png"]).exists()
        assert f["alt"]
    # El título de la figura 3 se calcula desde los datos y el texto
    # alternativo nombra a los países de referencia.
    assert figuras[2]["titulo"].startswith("1 países superan a Chile")
    assert "Argentina" in figuras[2]["alt"]
    assert (tmp_path / "03_posicion.html").exists()
