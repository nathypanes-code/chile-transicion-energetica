# Chile y la transición energética en América Latina

**Big Idea tentativa.** Monitorear conjuntamente la participación renovable y la intensidad energética permite al Gobierno Regional Metropolitano identificar referencias nacionales comparables para sus estudios de transición energética. La Big Idea definitiva y los hallazgos se calculan al regenerar la página con datos WDI.

**Página publicada:** https://USUARIO.github.io/REPOSITORIO/  
Antes de entregar, reemplazar USUARIO y REPOSITORIO en este documento y verificar el enlace.

## 2. Estado

[![pipeline](https://github.com/USUARIO/REPOSITORIO/actions/workflows/pipeline.yml/badge.svg)](https://github.com/USUARIO/REPOSITORIO/actions/workflows/pipeline.yml)

## 3. Audiencia y decisión

Consultora de datos para el equipo de planificación y desarrollo sostenible del Gobierno Regional Metropolitano. La página permite seleccionar comparadores internacionales y orientar estudios e indicadores de seguimiento de transición energética. No estima el desempeño energético metropolitano.

Preguntas:
1. ¿Cómo ha evolucionado la participación de renovables y la intensidad energética de Chile frente a otras economías latinoamericanas seleccionadas?
2. ¿Qué países tienen a la vez mayor participación renovable y menor intensidad energética que Chile?

Se conserva la fuente, los 16 países, la lógica de caché, el panel y la comparación con mediana de la Entrega 1 del Grupo 4; se cambia la pregunta. Se reutiliza el indicador renovable y se incorpora intensidad de energía primaria. No se repite el análisis de PIB, urbanización y CO₂ ni el de parques.

## 4. Cómo reproducir

**En Codespaces**: en el repositorio pulsar Code → Codespaces → Create codespace on main. Se utiliza Python 3.12 con el devcontainer incluido; esperar a que se instalen las dependencias. En la terminal, ejecutar:

```bash
python --version
pip install -r requirements.txt
ruff check .
pytest
python src/pipeline.py --salida site
python -m http.server 8000 --directory site
```

En Ports, abrir el puerto 8000. En local, abrir http://localhost:8000. Detener con Ctrl+C.

**En local**: clonar, entrar a la carpeta y crear un entorno Python 3.12.

```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
cd REPOSITORIO
python -m venv .venv
```

Activar con `source .venv/bin/activate` en Bash/macOS/Linux o `.venv\Scripts\Activate.ps1` en PowerShell. Luego ejecutar los mismos comandos anteriores. Si se usa otro intérprete, asegurarse de que `python` y `pip` pertenezcan al entorno.

**Parámetros:** `python src/pipeline.py --help`. Para forzar una consulta:

```bash
python src/pipeline.py --salida site --ttl 0
```

La fecha final predeterminada es el año actual; se eligen automáticamente los años con ambos indicadores completos para los 16 países. Se requiere al menos dos años completos. Ejemplo de consulta acotada: `python src/pipeline.py --inicio 2005 --fin 2024 --salida site`.

**Salidas:** index.html, cuatro PNG, un HTML Plotly autónomo, panel.csv y calidad.csv. Las figuras, hallazgos, Big Idea y fechas se generan desde los datos reales. La carpeta site/ y la caché no se versionan. Las pruebas contienen exclusivamente datos sintéticos para verificar transformaciones; no son información del Banco Mundial.

**Automatización:** activar Settings → Pages → Source: GitHub Actions. El workflow comprueba Ruff y pytest en cada PR; en main, ejecuciones manuales y lunes 12:00 UTC, descarga datos, genera el sitio y lo publica. Si la API falla y existe una caché válida, la página señala su procedencia y fecha; si no existen datos suficientes, el workflow falla, no inventa resultados y no reemplaza la página desplegada.

## 5. Estructura

```text
.
├── .devcontainer/devcontainer.json
├── .github/
│   ├── ISSUE_TEMPLATE/propuesta.md
│   ├── pull_request_template.md
│   └── workflows/pipeline.yml
├── data/.gitkeep              # data/cache/ ignorada
├── notebooks/01_exploracion.ipynb
├── src/
│   ├── datos.py               # API, caché, limpieza, cobertura, métricas
│   ├── figuras.py             # cuatro figuras y textos alternativos
│   └── pipeline.py            # CLI, logging, generación de página
├── tests/test_datos.py
├── .gitignore
├── LICENSE                    # licencia del código, pendiente ratificación equipo
├── pyproject.toml
├── README.md
└── requirements.txt
```

## 6. Datos

- Fuente: Banco Mundial, WDI, API de indicadores v2. [Documentación API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581).
- [EG.FEC.RNEW.ZS](https://data.worldbank.org/indicator/EG.FEC.RNEW.ZS): participación renovable en consumo final de energía (%).
- [EG.EGY.PRIM.PP.KD](https://data.worldbank.org/indicator/EG.EGY.PRIM.PP.KD): intensidad de energía primaria (MJ por USD de PIB PPA constante de 2021).
- Consulta: `https://api.worldbank.org/v2/country/CHL;ARG;BRA;URY;PRY;BOL;PER;COL;ECU;MEX;CRI;PAN;GTM;HND;SLV;NIC/indicator/EG.FEC.RNEW.ZS?format=json&source=2&date=2005:2026&per_page=1000`. La fecha final se parametriza.
- Licencia publicada en las fichas WDI: **CC BY 4.0**. Fuente original: Tracking SDG 7: The Energy Progress Report (IEA, IRENA, ONU, Banco Mundial, OMS). El catálogo incluye una nota de licencia IEA CC BY-NC 3.0 IGO; este proyecto es académico y no comercial. Respetar la atribución y verificar los términos originales si se cambia el uso. La licencia MIT corresponde únicamente al código; no relicencia datos.
- Frecuencia de publicación: series anuales, sujetas a rezagos y revisiones de los organismos responsables. Consulta del proyecto semanal; no implica nuevos datos cada semana. La página distingue el último año comparable, la fecha de extracción (API/caché), la metadata de actualización WDI y la fecha de regeneración.
- Países: Chile, Argentina, Brasil, Uruguay, Paraguay, Bolivia, Perú, Colombia, Ecuador, México, Costa Rica, Panamá, Guatemala, Honduras, El Salvador y Nicaragua. No es el universo completo de América Latina.
- Calidad: se espera una clave por país-año-indicador. Se separan las combinaciones no recibidas, nulos recibidos, inválidos y válidos; se eliminan duplicados idénticos y se aborta ante contradicciones. Renovables admiten 0–100; intensidad debe ser estrictamente positiva. No se imputan valores ni se elimina un atípico válido. Se informan atípicos por 1,5 RIC en el último año comparable. El período comienza en 2005 y termina en el último año de cobertura conjunta completa; los huecos de cobertura no se interpolan.
- Comparación: mediana simple de los otros 15 países, no promedio ponderado; mejora simultánea definida como aumento de renovables (pp) y reducción de intensidad (%); referencias del último año con renovables estrictamente mayores e intensidad estrictamente menor que Chile.
- Límites: la intensidad energética depende de estructura productiva, clima y tecnología; no mide aisladamente la eficiencia técnica. El análisis es descriptivo, nacional y no causal. Las métricas no permiten evaluar inequidad territorial.
- Datos sin microdatos personales, descargas pequeñas. Confirmar en Actions un tiempo de ejecución inferior a 10 minutos.

## 7. Equipo, contribuciones y uso de IA

Grupo 4, Universidad de Las Américas, Diplomado en Ingeniería de Datos con Python, DPL1056.

| Integrante | Rol propuesto (confirmar) | PR principales reales |
|---|---|---|
| Christian Alt Trunce | Extracción, caché y calidad | Completar con enlaces reales |
| María José Nuñez Collao | Visualizaciones y comunicación | Completar con enlaces reales |
| Mónica Panes Martínez | Transformación, pruebas y pipeline | Completar con enlaces reales |

Cada integrante debe tener 6 commits propios Conventional Commits, 2 PR propios integrados vinculados a issues asignados y 2 revisiones de PR ajenos con aprobación y comentario sustantivo, desde 01-12-2026. No se certifican contribuciones hasta revisar el historial real. Todos los cambios deben entrar por PR con una aprobación en main protegida.

**Origen y uso de IA:** se reutilizan procedimientos del notebook Entrega 1 del Grupo 4 (DPL1056, 2026), especialmente API WDI, caché, universo de países, validación de rangos, panel y mediana. Se utilizó ChatGPT (OpenAI, 2026) como apoyo para reformular preguntas, modularizar el código, diseñar visualizaciones, proponer pruebas y workflow, redactar documentación y revisar consistencia. El equipo debe revisar, ejecutar, validar los resultados y comprender el código antes de publicar. Las contribuciones y la revisión se registran con las cuentas personales reales. Ratificar la licencia MIT del código con el equipo y documentar otros materiales de terceros y su licencia cuando corresponda.

**Antes de la entrega:** completar URL de repositorio/página/Release, comprobar Actions y el sitio, sustituir contribuciones propuestas por información real, crear etiqueta anotada y Release. Los resultados efectivos y el historial no pueden suplirse con capturas o números inventados.
