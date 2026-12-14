"""Visualizaciones explicativas y textos alternativos calculados."""

from pathlib import Path

import matplotlib

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import plotly.graph_objects as go
from datos import ETIQUETAS
matplotlib.use("Agg")

AZUL = "#0072B2"
GRIS = "#8C969E"
NARANJA = "#D55E00"
VERDE = "#009E73"
FUENTE = "Fuente: Banco Mundial, WDI (Tracking SDG 7). Elaboración Grupo 4."


def numero(x, dec=1, signo=False):
    formato = f"{'+' if signo else ''}.{dec}f"
    return format(x, formato).replace(".", ",")


def brecha(valor, unidad, dec=1):
    redondeado = round(valor, dec)
    if redondeado == 0:
        return "iguala la mediana"
    verbo = "supera" if redondeado > 0 else "está por debajo de"
    return f"{verbo} la mediana en {numero(abs(redondeado), dec)} {unidad}"


def guardar(fig, ruta, titulo):
    fig.suptitle(titulo, x=0.05, ha="left", fontsize=15, fontweight="bold", wrap=True)
    fig.text(0.05, 0.015, FUENTE, fontsize=9, color="#45545d")
    fig.tight_layout(rect=(0, 0.07, 1, 0.89))
    fig.savefig(ruta, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generar_figuras(panel, corte, cambios, anios, r, salida):
    salida = Path(salida)
    figuras = []
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

    # 1. Comparación: ranking de participación renovable.
    titulo = f"En {r['fin']}, Chile {brecha(r['brecha_ren'], 'pp')} en renovables"
    orden = corte.sort_values("renovables")
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh(orden["pais"], orden["renovables"],
            color=[AZUL if c == "CHL" else GRIS for c in orden["codigo"]])
    ax.axvline(r["mediana_ren"], color=NARANJA, linestyle="--", label="Mediana de otros países")
    ax.set(xlabel="Participación renovable (%)", xlim=(0, 100))
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=0.2)
    guardar(fig, salida / "01_renovables.png", titulo)
    figuras.append({
        "titulo": titulo, "png": "01_renovables.png",
        "alt": f"Barras de {r['n']} países. Chile: {numero(r['renovables'])} %; "
               f"mediana de los otros: {numero(r['mediana_ren'])} %.",
    })

    # 2. Tendencia: facetas con unidades y años comparables, sin doble eje.
    titulo = f"De {r['inicio']} a {r['fin']}: renovables {numero(r['cambio_ren'], signo=True)} pp e intensidad {numero(r['cambio_int'], signo=True)} % en Chile"
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
    # Reindexar todos los años para mostrar discontinuidades de cobertura.
    todos = range(anios[0], anios[-1] + 1)
    muestra = panel.loc[panel["anio"].isin(anios)]
    for ax, var in zip(axes, ETIQUETAS):
        chile = muestra[muestra["codigo"].eq("CHL")].set_index("anio")[var].reindex(todos)
        mediana = muestra[muestra["codigo"].ne("CHL")].groupby("anio")[var].median().reindex(todos)
        ax.plot(chile, color=AZUL, label="Chile", linewidth=2.5, marker="o", markersize=3)
        ax.plot(mediana, color=GRIS, label="Mediana de otros países", linestyle="--", marker="s", markersize=3)
        ax.set(title=ETIQUETAS[var], xlabel="Año", ylim=(0, 100) if var == "renovables" else (0, None))
        ax.xaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
        ax.grid(axis="y", alpha=0.25)
        ax.legend(fontsize=9)
    guardar(fig, salida / "02_trayectorias.png", titulo)
    figuras.append({
        "titulo": titulo, "png": "02_trayectorias.png",
        "alt": f"Dos series temporales comparan Chile y la mediana de los otros países; "
               f"cambios de Chile: {numero(r['cambio_ren'], signo=True)} puntos porcentuales "
               f"y {numero(r['cambio_int'], signo=True)} % de intensidad. Los huecos indican cobertura incompleta.",
    })

    # 3. Interactividad: comparar posición conjunta en cada año completo.
    titulo = f"{len(r['referencias'])} países superan a Chile en ambos indicadores en {r['fin']}"
    fig = go.Figure()
    # Tres trazas por año: otros países, referencias del año y Chile.
    estilos = [
        ("Otros países", GRIS, "circle", 9, "markers"),
        ("Más renovables y menor intensidad que Chile", VERDE, "circle", 11, "markers"),
        ("Chile", AZUL, "diamond", 13, "markers+text"),
    ]
    for i, anio in enumerate(anios):
        d = muestra[muestra["anio"].eq(anio)]
        chile = d[d["codigo"].eq("CHL")]
        otros = d[d["codigo"].ne("CHL")]
        es_ref = (otros["renovables"].gt(chile["renovables"].iloc[0])
                  & otros["intensidad"].lt(chile["intensidad"].iloc[0]))
        for grupo, (nombre, color, simbolo, tam, modo) in zip(
                (otros[~es_ref], otros[es_ref], chile), estilos):
            fig.add_trace(go.Scatter(
                x=grupo["intensidad"], y=grupo["renovables"], text=grupo["pais"],
                mode=modo, textposition="top center", name=nombre,
                marker={"size": tam, "color": color, "symbol": simbolo},
                textfont={"color": color},
                hovertemplate="%{text}<br>Intensidad: %{x:.2f}<br>Renovables: %{y:.1f}%<extra></extra>",
                visible=i == len(anios) - 1,
            ))
    max_int = float(muestra["intensidad"].max()) * 1.12
    pasos = [
        {"label": str(anio), "method": "update", "args": [
            {"visible": [j // 3 == i for j in range(3 * len(anios))]},
            {"title": f"Posición conjunta en {anio}: más renovables y menor intensidad"},
        ]} for i, anio in enumerate(anios)
    ]
    fig.update_layout(
        title=f"Posición conjunta en {anios[-1]}", template="plotly_white", height=520,
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0},
        xaxis={"title": ETIQUETAS["intensidad"], "range": [0, max_int]},
        yaxis={"title": ETIQUETAS["renovables"], "range": [0, 100]},
        sliders=[{"active": len(anios) - 1, "steps": pasos, "currentvalue": {"prefix": "Año: "}}],
        margin={"t": 70, "b": 125, "l": 80, "r": 24},
        annotations=[{"text": FUENTE, "xref": "paper", "yref": "paper",
                      "x": 0, "y": -0.36, "showarrow": False, "xanchor": "left", "font": {"size": 10}}],
    )
    fig.write_html(salida / "03_posicion.html", include_plotlyjs=True, full_html=True)
    # Versión estática del último año para lectura y accesibilidad.
    fig2, ax = plt.subplots(figsize=(10, 6))
    # Cuadrante objetivo: más renovables y menor intensidad que Chile.
    ax.fill_between([0, r["intensidad"]], r["renovables"], 100, color=VERDE, alpha=0.07, zorder=0)
    ax.text(0.1, 96, "Más renovables y menor intensidad que Chile", color=VERDE,
            fontsize=9, va="top")
    etiquetados = []
    for _, fila in corte.sort_values("intensidad").iterrows():
        es_chile = fila["codigo"] == "CHL"
        es_ref = fila["pais"] in r["referencias"]
        color = AZUL if es_chile else VERDE if es_ref else GRIS
        ax.scatter(fila["intensidad"], fila["renovables"], c=color,
                   marker="D" if es_chile else "o", s=90 if es_chile else 55 if es_ref else 40)
        if es_chile or es_ref:
            x, y = fila["intensidad"], fila["renovables"]
            # Si hay otro país etiquetado muy cerca, la etiqueta va bajo el punto.
            cerca = any(abs(x - x0) < 0.2 and abs(y - y0) < 5 for x0, y0 in etiquetados)
            etiquetados.append((x, y))
            ax.annotate(fila["pais"], (x, y), xytext=(6, -13 if cerca else 5),
                        textcoords="offset points", color=color, fontsize=9,
                        fontweight="bold" if es_chile else "normal")
    ax.axvline(r["intensidad"], linestyle=":", color=NARANJA)
    ax.axhline(r["renovables"], linestyle=":", color=NARANJA)
    ax.set(xlabel=ETIQUETAS["intensidad"], ylabel=ETIQUETAS["renovables"],
           xlim=(0, max_int), ylim=(0, 100))
    guardar(fig2, salida / "03_posicion.png", titulo)
    figuras.append({
        "titulo": titulo, "png": "03_posicion.png", "html": "03_posicion.html",
        "alt": f"Dispersión de renovables frente a intensidad energética. Chile es un rombo azul; "
               f"{len(r['referencias'])} países, en verde, tienen estrictamente más renovables y "
               f"menor intensidad: {', '.join(r['referencias']) or 'ninguno'}.",
    })

    # 4. Cambios acumulados: diferencia en pp y cambio relativo (%).
    mejoras = cambios[(cambios["renovables_pp"] > 0) & (cambios["intensidad_pct"] < 0)]
    titulo = f"{len(mejoras)} de {r['n']} países aumentan renovables y reducen intensidad ({r['inicio']}–{r['fin']})"
    fig, ax = plt.subplots(figsize=(10.5, 6.6))
    for _, fila in cambios.iterrows():
        chil = fila["codigo"] == "CHL"
        ax.scatter(fila["intensidad_pct"], fila["renovables_pp"], c=AZUL if chil else GRIS,
                   marker="D" if chil else "o", s=95 if chil else 42)
        if chil:
            ax.annotate("Chile", (fila["intensidad_pct"], fila["renovables_pp"]), xytext=(6, 7),
                        textcoords="offset points", color=AZUL, fontweight="bold")
    ax.axhline(0, color="#65727A", linestyle="--")
    ax.axvline(0, color="#65727A", linestyle="--")
    ax.set(xlabel="Variación de intensidad energética (%)",
           ylabel="Cambio de participación renovable (pp)")
    # Mantener los cuatro cuadrantes visibles incluso si todos los valores
    # observados se concentran en uno de ellos.
    margen_x = max(float(cambios["intensidad_pct"].abs().max()) * 0.12, 1)
    margen_y = max(float(cambios["renovables_pp"].abs().max()) * 0.12, 1)
    ax.set_xlim(min(0, cambios["intensidad_pct"].min()) - margen_x,
                max(0, cambios["intensidad_pct"].max()) + margen_x)
    ax.set_ylim(min(0, cambios["renovables_pp"].min()) - margen_y,
                max(0, cambios["renovables_pp"].max()) + margen_y)
    ax.grid(alpha=0.18)
    guardar(fig, salida / "04_cambios.png", titulo)
    figuras.append({
        "titulo": titulo, "png": "04_cambios.png",
        "alt": f"Cuadrantes de cambios acumulados: {len(mejoras)} países mejoraron ambas métricas. "
               f"Chile: {numero(r['cambio_int'], signo=True)} % de intensidad y "
               f"{numero(r['cambio_ren'], signo=True)} pp de renovables.",
    })
    return figuras
