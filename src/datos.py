"""Extracción WDI y transformación del panel país-año-indicador."""

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

LOG = logging.getLogger(__name__)
PAISES = {
    "CHL": "Chile", "ARG": "Argentina", "BRA": "Brasil", "URY": "Uruguay",
    "PRY": "Paraguay", "BOL": "Bolivia", "PER": "Perú", "COL": "Colombia",
    "ECU": "Ecuador", "MEX": "México", "CRI": "Costa Rica", "PAN": "Panamá",
    "GTM": "Guatemala", "HND": "Honduras", "SLV": "El Salvador",
    "NIC": "Nicaragua",
}
INDICADORES = {
    "renovables": "EG.FEC.RNEW.ZS",
    "intensidad": "EG.EGY.PRIM.PP.KD",
}
ETIQUETAS = {
    "renovables": "Energía renovable (% del consumo final)",
    "intensidad": "Intensidad energética (MJ/USD PPA 2021)",
}
CLAVES = ["codigo", "anio", "variable"]
API = "https://api.worldbank.org/v2"
MAX_BYTES = 10_000_000


def validar_respuesta(respuesta):
    """Valida estructura y metadatos antes de utilizar o guardar una respuesta."""
    if not isinstance(respuesta, list) or len(respuesta) != 2:
        raise ValueError("La API no devolvió metadatos y observaciones")
    meta, filas = respuesta
    if not isinstance(meta, dict) or not isinstance(filas, list):
        raise ValueError("Respuesta WDI inválida")
    if not {"page", "pages", "total"}.issubset(meta):
        raise ValueError("Faltan metadatos de paginación")
    if int(meta["pages"]) < 1 or int(meta["total"]) < 1:
        raise ValueError("La consulta no devolvió observaciones")
    return meta, filas


def descargar_indicador(variable, inicio, fin, cache, ttl=24):
    """Descarga un indicador completo; reutiliza caché válido ante fallas."""
    codigo = INDICADORES[variable]
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    archivo = cache / f"{codigo}_{inicio}_{fin}.json"
    respaldo = None
    if archivo.exists():
        try:
            candidato = json.loads(archivo.read_text(encoding="utf-8"))
            if not isinstance(candidato["filas"], list) or not candidato["filas"]:
                raise ValueError("Caché vacío")
            if not all(
                isinstance(fila, dict) and fila["indicator"]["id"] == codigo
                and fila["countryiso3code"] in PAISES
                and inicio <= int(fila["date"]) <= fin
                and "value" in fila for fila in candidato["filas"]
            ):
                raise ValueError("Caché con registros incorrectos")
            datetime.fromisoformat(candidato["descarga_utc"])
            candidato["actualizacion_wdi"]
            respaldo = candidato
            if ttl > 0 and time.time() - archivo.stat().st_mtime < ttl * 3600:
                LOG.info("%s: caché vigente", variable)
                return respaldo["filas"], {**respaldo, "origen": "caché vigente"}
        except (OSError, ValueError, KeyError, TypeError):
            LOG.warning("Caché inválido: %s", archivo.name)
    url = f"{API}/country/{';'.join(PAISES)}/indicator/{codigo}"
    try:
        registros = []
        pagina = 1
        total = None
        while True:
            params = urlencode({
                "format": "json", "source": 2, "date": f"{inicio}:{fin}",
                "per_page": 1000, "page": pagina,
            })
            for intento in range(3):
                try:
                    req = Request(f"{url}?{params}", headers={"User-Agent": "UDLA-DPL1056-PI/1.0"})
                    with urlopen(req, timeout=25) as respuesta:
                        contenido = respuesta.read(MAX_BYTES + 1)
                    if len(contenido) > MAX_BYTES:
                        raise ValueError("Respuesta mayor al límite permitido")
                    meta, filas = validar_respuesta(json.loads(contenido))
                    break
                except (URLError, OSError, ValueError) as error:
                    if intento == 2:
                        raise RuntimeError("Descarga WDI fallida") from error
                    LOG.warning("%s: reintento %d", variable, intento + 1)
                    time.sleep(2 ** intento)
            if int(meta["page"]) != pagina:
                raise ValueError("Página distinta de la solicitada")
            if total is None:
                total = int(meta["total"])
            if total != int(meta["total"]) or int(meta["pages"]) > 20:
                raise ValueError("Paginación inconsistente")
            registros.extend(filas)
            if pagina >= int(meta["pages"]):
                break
            pagina += 1
        if len(registros) != total:
            raise ValueError("Total de registros incompleto")
        if not all(
            fila["indicator"]["id"] == codigo and fila["countryiso3code"] in PAISES
            and inicio <= int(fila["date"]) <= fin and "value" in fila
            for fila in registros
        ):
            raise ValueError("Registros incoherentes con la consulta")
        datos = {
            "filas": registros,
            "descarga_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "actualizacion_wdi": str(meta.get("lastupdated") or "no informada"),
        }
        temporal = archivo.with_suffix(".tmp")
        temporal.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        temporal.replace(archivo)
        LOG.info("%s: %d registros desde WDI", variable, len(registros))
        return registros, {**datos, "origen": "API"}
    except (RuntimeError, OSError, ValueError, KeyError, TypeError) as error:
        if respaldo is None:
            raise RuntimeError(f"No hay datos válidos para {variable}") from error
        LOG.warning("%s: se usa respaldo anterior debido a %s", variable, error)
        return respaldo["filas"], {**respaldo, "origen": "caché anterior"}


def cargar_wdi(inicio, fin, cache, ttl=24):
    registros, trazabilidad = [], []
    for variable in INDICADORES:
        filas, meta = descargar_indicador(variable, inicio, fin, cache, ttl)
        for fila in filas:
            if fila["indicator"]["id"] != INDICADORES[variable]:
                raise ValueError("Indicador inesperado")
            registros.append({
                "codigo": fila["countryiso3code"], "anio": int(fila["date"]),
                "variable": variable, "valor": fila["value"],
            })
        trazabilidad.append({"variable": variable, **{
            clave: meta[clave] for clave in ("origen", "descarga_utc", "actualizacion_wdi")
        }})
    return pd.DataFrame(registros), pd.DataFrame(trazabilidad)


def limpiar_panel(raw, inicio, fin, paises=PAISES):
    """Reindexa claves esperadas, distingue ausencias y controla rangos."""
    raw = raw[CLAVES + ["valor"]].copy()
    duplicados = int(raw.duplicated().sum())
    raw = raw.drop_duplicates()
    if raw.duplicated(CLAVES).any():
        raise ValueError("Valores contradictorios para la misma clave")
    esperado = pd.MultiIndex.from_product(
        [paises, range(inicio, fin + 1), INDICADORES], names=CLAVES
    )
    if not pd.MultiIndex.from_frame(raw[CLAVES]).difference(esperado).empty:
        raise ValueError("Claves fuera del universo esperado")
    raw["recibido"] = True
    largo = raw.set_index(CLAVES).reindex(esperado).reset_index()
    largo["recibido"] = largo["recibido"].eq(True)
    original = largo["valor"]
    numerico = pd.to_numeric(original, errors="coerce")
    renov = largo["variable"].eq("renovables")
    invalido = original.notna() & (
        ~np.isfinite(numerico) | (renov & ~numerico.between(0, 100))
        | (~renov & numerico.le(0))
    )
    largo["ausente"] = ~largo["recibido"]
    largo["nulo_recibido"] = largo["recibido"] & original.isna()
    largo["invalido"] = invalido
    largo["valor"] = numerico.mask(invalido)
    perfil = largo.groupby("variable").agg(
        esperados=("valor", "size"), ausentes=("ausente", "sum"),
        nulos_recibidos=("nulo_recibido", "sum"),
        invalidos=("invalido", "sum"), validos=("valor", "count"),
    ).reset_index()
    perfil["cobertura_pct"] = 100 * perfil["validos"] / perfil["esperados"]
    panel = largo.pivot(index=["codigo", "anio"], columns="variable", values="valor")
    panel = panel.reset_index().rename_axis(None, axis=1)
    panel["pais"] = panel["codigo"].map(paises)
    return panel, perfil, duplicados


def seleccionar_anios(panel, n_paises=len(PAISES)):
    """Años con ambos indicadores para todos los países, mínimo dos."""
    completos = panel.dropna(subset=list(INDICADORES))
    conteos = completos.groupby("anio")["codigo"].nunique()
    anios = sorted(conteos[conteos.eq(n_paises)].index.astype(int).tolist())
    if len(anios) < 2:
        raise ValueError("Se requieren al menos dos años de cobertura conjunta completa")
    return anios


def detectar_atipicos(corte):
    """Tukey por indicador en el último año; señal estadística, no eliminación."""
    filas = []
    for var in INDICADORES:
        q1, q3 = corte[var].quantile([0.25, 0.75])
        ric = q3 - q1
        for _, fila in corte.loc[~corte[var].between(q1 - 1.5 * ric, q3 + 1.5 * ric)].iterrows():
            filas.append({"Indicador": ETIQUETAS[var], "País": fila["pais"], "Valor": fila[var]})
    return pd.DataFrame(filas, columns=["Indicador", "País", "Valor"])


def calcular_resultados(panel, anios):
    """Compara Chile con la mediana de los otros países y calcula cambios."""
    corte = panel.loc[panel["anio"].eq(anios[-1])].copy()
    base = panel.loc[panel["anio"].eq(anios[0])].set_index("codigo")
    actual = corte.set_index("codigo")
    cambios = actual[["pais", *INDICADORES]].copy()
    cambios["renovables_pp"] = actual["renovables"] - base["renovables"]
    cambios["intensidad_pct"] = 100 * (actual["intensidad"] / base["intensidad"] - 1)
    chile = actual.loc["CHL"]
    otros = actual.drop(index="CHL")
    brecha_ren = chile["renovables"] - otros["renovables"].median()
    brecha_int = chile["intensidad"] - otros["intensidad"].median()
    referencias = otros.loc[
        otros["renovables"].gt(chile["renovables"])
        & otros["intensidad"].lt(chile["intensidad"]), "pais"
    ].sort_values().tolist()
    return corte, cambios.reset_index(), {
        "inicio": anios[0], "fin": anios[-1], "n": len(corte),
        "renovables": float(chile["renovables"]),
        "intensidad": float(chile["intensidad"]),
        "mediana_ren": float(otros["renovables"].median()),
        "mediana_int": float(otros["intensidad"].median()),
        "brecha_ren": float(brecha_ren), "brecha_int": float(brecha_int),
        "cambio_ren": float(cambios.loc["CHL", "renovables_pp"]),
        "cambio_int": float(cambios.loc["CHL", "intensidad_pct"]),
        "referencias": referencias,
    }
