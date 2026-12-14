"""Punto de entrada: python src/pipeline.py --salida site."""

import argparse
import html
import logging
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from datos import (
    ETIQUETAS,
    PAISES,
    calcular_resultados,
    cargar_wdi,
    detectar_atipicos,
    limpiar_panel,
    seleccionar_anios,
)
from figuras import brecha, generar_figuras, numero

RAIZ = Path(__file__).resolve().parents[1]
LOG = logging.getLogger(__name__)


def escribir_pagina(salida, figuras, r, perfil, duplicados, atipicos, trazabilidad, anios, inicio, fin):
    esc = html.escape
    fecha = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    referencias = ", ".join(r["referencias"]) or "ningún país cumple ambos criterios estrictos"
    if r["referencias"]:
        recomendacion = "Analizar las políticas y estructuras energéticas de estos países como posibles referencias, verificando su comparabilidad con Chile."
    else:
        recomendacion = "Estudiar por separado países destacados en cada indicador y las condiciones estructurales que explican sus diferencias."
    big = (
        f"En {r['fin']}, Chile {brecha(r['brecha_ren'], 'pp')} en participación renovable "
        f"y {brecha(r['brecha_int'], 'MJ/USD PPA', 2)} en intensidad energética; "
        "monitorear ambos indicadores permite identificar oportunidades para la transición energética."
    )
    bloques = []
    for i, f in enumerate(figuras, 1):
        interactivo = ""
        if "html" in f:
            interactivo = (f'<p>Selecciona un año y explora los países con el cursor. <a href="{esc(f["html"])}">'
                           "Abrir gráfico interactivo en pantalla completa</a>.</p>"
                           f'<iframe src="{esc(f["html"])}" title="Posición energética por año" loading="lazy"></iframe>')
        bloques.append(f'<article><h3>{i}. {esc(f["titulo"])}</h3>'
                       f'<img src="{esc(f["png"])}" alt="{esc(f["alt"])}">'
                       f'<p class="nota">{esc(f["alt"])} Fuente: WDI.</p>{interactivo}</article>')
    p = perfil.copy()
    p["variable"] = p["variable"].map(ETIQUETAS)
    p = p.rename(columns={"variable": "Indicador", "esperados": "Esperados", "ausentes": "No recibidos",
                          "nulos_recibidos": "Nulos recibidos", "invalidos": "Inválidos",
                          "validos": "Válidos", "cobertura_pct": "Cobertura (%)"})
    tr = trazabilidad.copy()
    tr["variable"] = tr["variable"].map(ETIQUETAS)
    tr = tr.rename(columns={"variable": "Indicador", "origen": "Origen", "descarga_utc": "Descarga UTC",
                            "actualizacion_wdi": "Actualización de la API"})
    aviso = ""
    if trazabilidad["origen"].ne("API").any():
        aviso = "<p class='aviso'>Se utilizaron datos en caché. Consulte las fechas de extracción; la regeneración de la página no equivale a una actualización de la fuente.</p>"
    cuerpo = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Chile y la transición energética</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f5f6;color:#152c36;font:17px/1.65 system-ui,sans-serif}}
main{{max-width:1050px;margin:auto;padding:0 22px 55px}}header{{background:#143e51;color:white;padding:42px 22px}}
header div{{max-width:1006px;margin:auto}}h1{{font-size:clamp(2rem,5vw,3.5rem);line-height:1.12;margin:8px 0 16px}}
h2{{font-size:1.8rem;line-height:1.2;margin-top:42px}}h3{{font-size:1.18rem;line-height:1.35}}
p{{margin:12px 0}}.lead{{font-size:1.25rem;max-width:850px}}.meta{{font-size:.88rem;opacity:.9}}
nav{{display:flex;gap:18px;flex-wrap:wrap;padding:18px 0}}a{{color:#005b91;text-underline-offset:3px}}
header a{{color:white}}.tarjetas{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}
.tarjeta,article,section.calidad{{background:white;border:1px solid #d6e0e4;border-radius:12px;padding:20px}}
.tarjeta strong{{font-size:2rem;color:#0072b2;display:block;line-height:1.25}}article{{margin:18px 0}}
img{{max-width:100%;height:auto;display:block;margin:auto}}iframe{{width:100%;height:575px;border:1px solid #d6e0e4;border-radius:8px}}
.nota{{font-size:.9rem;color:#465963}}.tabla{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:.9rem}}
th,td{{padding:8px;text-align:left;border-bottom:1px solid #d6e0e4}}th{{background:#e6eef1}}.aviso{{background:#fff1d7;padding:12px;border-left:4px solid #b56600}}
footer{{margin-top:40px;border-top:1px solid #d6e0e4;padding-top:18px;font-size:.9rem}}a:focus-visible{{outline:3px solid #d55e00}}
</style></head><body><header><div><p class="meta">UDLA · DPL1056 · Grupo 4</p>
<h1>Chile y la transición energética en América Latina</h1><p class="lead">{esc(big)}</p>
<p class="meta">Último año comparable: {r['fin']} · {r['n']} economías seleccionadas · Página generada: {fecha}</p>
</div></header><main><nav aria-label="Navegación"><a href="#hallazgos">Hallazgos</a><a href="#figuras">Figuras</a><a href="#calidad">Calidad y datos</a><a href="#decision">Recomendaciones</a></nav>
<p>Para el equipo de planificación del Gobierno Regional Metropolitano. La comparación nacional orienta estudios de referencia para diseñar indicadores de seguimiento regional; no evalúa directamente el desempeño energético de la región.</p>
{aviso}
<div class="tarjetas">
<div class="tarjeta"><strong>{numero(r['renovables'])}%</strong>Participación renovable de Chile</div>
<div class="tarjeta"><strong>{numero(r['intensidad'], 2)}</strong>MJ por USD PPA 2021 en Chile</div>
<div class="tarjeta"><strong>{len(r['referencias'])}</strong>Países con más renovables y menor intensidad</div></div>
<h2 id="hallazgos">Hallazgos</h2><ul>
<li>En {r['fin']}, la mediana de los demás países es {numero(r['mediana_ren'])}% de renovables y {numero(r['mediana_int'], 2)} MJ/USD PPA de intensidad.</li>
<li>Entre {r['inicio']} y {r['fin']}, la participación renovable chilena cambió {numero(r['cambio_ren'], signo=True)} pp y la intensidad energética {numero(r['cambio_int'], signo=True)}%.</li>
<li>Referencias simultáneas frente a Chile: {esc(referencias)}.</li></ul>
<h2 id="figuras">La evidencia en cuatro figuras</h2>{''.join(bloques)}
<h2 id="calidad">Calidad y cobertura</h2><section class="calidad">
<p>Universo fijo: {len(PAISES)} países, {inicio}–{fin}, dos indicadores. Años con cobertura conjunta completa: {esc(', '.join(map(str, anios)))}. Se comparan únicamente esos años; no se imputan observaciones.
Duplicados idénticos retirados: {duplicados}. Los valores no numéricos, renovables fuera de 0–100 o intensidad no positiva pasan a faltantes.
Duplicados contradictorios detienen el pipeline. Los valores atípicos válidos (1,5 RIC, último año comparable) se conservan.</p>
<div class="tabla">{p.to_html(index=False, float_format=lambda x: f'{x:.1f}')}</div>
<h3>Atípicos potenciales</h3>{'<p>No se detectaron con el criterio aplicado.</p>' if atipicos.empty else '<div class="tabla">' + atipicos.to_html(index=False, float_format=lambda x: f'{x:.2f}') + '</div>'}
<h3>Trazabilidad</h3><div class="tabla">{tr.to_html(index=False)}</div>
<p>Limitaciones: el grupo incluye 16 países (no toda América Latina); las medianas no ponderan por población o PIB. La intensidad también responde a estructura productiva, clima y geografía; no equivale a eficiencia técnica pura. Renovables incluyen distintas tecnologías y usos finales. Los datos se revisan y publican con rezago; la comparación no prueba causalidad ni permite inferir resultados metropolitanos.</p>
<p><a href="panel.csv">Descargar panel procesado</a> · <a href="calidad.csv">Descargar perfil de calidad</a></p></section>
<h2 id="decision">Recomendación para la decisión</h2><p>{esc(recomendacion)} Monitorear anualmente ambos indicadores, sin establecer una clasificación causal o una meta regional solamente a partir del ranking nacional. Complementar con información regional del sector energético.</p>
<footer><strong>Fuentes y licencias</strong><p>Banco Mundial, World Development Indicators:
<a href="https://data.worldbank.org/indicator/EG.FEC.RNEW.ZS">EG.FEC.RNEW.ZS</a> y
<a href="https://data.worldbank.org/indicator/EG.EGY.PRIM.PP.KD">EG.EGY.PRIM.PP.KD</a>.
Datos publicados bajo CC BY 4.0 en WDI; fuente original Tracking SDG 7: The Energy Progress Report (IEA, IRENA, ONU, Banco Mundial, OMS; nota IEA CC BY-NC 3.0 IGO). Uso académico no comercial. Verificar términos de fuentes originales para otros usos. Actualización de indicadores según publicación de las fuentes; consulta automática semanal.</p>
<p>Grupo 4: Christian Alt Trunce, María José Nuñez Collao y Mónica Panes Martínez.</p></footer></main></body></html>"""
    (salida / "index.html").write_text(cuerpo, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Regenera la historia energética con WDI")
    parser.add_argument("--salida", type=Path, default=RAIZ / "site")
    parser.add_argument("--cache", type=Path, default=RAIZ / "data" / "cache")
    parser.add_argument("--inicio", type=int, default=2005)
    parser.add_argument("--fin", type=int, default=datetime.now(timezone.utc).year)
    parser.add_argument("--ttl", type=float, default=24, help="Horas de vigencia; 0 fuerza consulta")
    args = parser.parse_args()
    if not 2000 <= args.inicio < args.fin <= datetime.now(timezone.utc).year or args.ttl < 0:
        parser.error("Verifique años (2000 a año actual) y TTL no negativo")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    LOG.info("Extracción %s–%s", args.inicio, args.fin)
    raw, trace = cargar_wdi(args.inicio, args.fin, args.cache, args.ttl)
    panel, calidad, duplicados = limpiar_panel(raw, args.inicio, args.fin)
    anios = seleccionar_anios(panel)
    corte, cambios, resultados = calcular_resultados(panel, anios)
    atipicos = detectar_atipicos(corte)
    destino = args.salida.resolve()
    if destino.exists() and not (destino / ".generado").is_file() and any(destino.iterdir()):
        raise RuntimeError("La salida no está vacía ni fue generada por este pipeline")
    destino.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as tmp:
        temp = Path(tmp)
        figuras = generar_figuras(panel, corte, cambios, anios, resultados, temp)
        escribir_pagina(temp, figuras, resultados, calidad, duplicados, atipicos, trace, anios, args.inicio, args.fin)
        panel.to_csv(temp / "panel.csv", index=False)
        calidad.to_csv(temp / "calidad.csv", index=False)
        (temp / ".generado").write_text("DPL1056", encoding="utf-8")
        shutil.copytree(temp, destino, dirs_exist_ok=True)
    LOG.info("Página generada en %s; año comparable: %s", destino, anios[-1])


if __name__ == "__main__":
    main()
