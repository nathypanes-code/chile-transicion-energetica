# Chile y la transición energética en América Latina

**Big Idea.** En 2021, Chile presenta una participación de energía renovable del 24,2 %, inferior en 6,4 puntos porcentuales a la mediana de los otros 15 países seleccionados, y una intensidad energética de 3,46 MJ/USD PPA, superior en 0,20 unidades a dicha mediana. El monitoreo conjunto de ambos indicadores permite identificar referencias internacionales y orientar estudios sobre la transición energética.

**Página publicada:** https://nathypanes-code.github.io/chile-transicion-energetica/


## 2. Estado

[![pipeline](https://github.com/nathypanes-code/chile-transicion-energetica/actions/workflows/pipeline.yml/badge.svg)](https://github.com/nathypanes-code/chile-transicion-energetica/actions/workflows/pipeline.yml)

## 3. Audiencia y decisión

Consultora de datos para el equipo de planificación y desarrollo sostenible del Gobierno Regional Metropolitano. La página permite seleccionar comparadores internacionales y orientar estudios e indicadores de seguimiento de transición energética. No estima el desempeño energético metropolitano.

Preguntas:
1. ¿Cómo ha evolucionado la participación de renovables y la intensidad energética de Chile frente a otras economías latinoamericanas seleccionadas?
2. ¿Qué países tienen a la vez mayor participación renovable y menor intensidad energética que Chile?

Se conserva la fuente, los 16 países, la lógica de caché, el panel y la comparación con mediana de la Entrega 1 del Grupo 4; se cambia la pregunta. Se reutiliza el indicador renovable y se incorpora intensidad de energía primaria. No se repite el análisis de PIB, urbanización y CO₂ ni el de parques.

## 4. Cómo reproducir

### Ejecución en GitHub Codespaces

En el repositorio, seleccionar Code → Codespaces → Create codespace on main.

El entorno utiliza Python 3.12. Abrir la terminal y ejecutar:

```bash
python --version
pip install -r requirements.txt
ruff check .
pytest
python src/pipeline.py --salida site
python -m http.server 8000 --directory site
```

En la pestaña Ports, abrir el puerto 8000 para visualizar la página generada.

### Ejecución en un computador local

Clonar el repositorio y crear un entorno virtual:

```bash
git clone https://github.com/nathypanes-code/chile-transicion-energetica.git
cd chile-transicion-energetica
python -m venv .venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Posteriormente, ejecutar:

```bash
pip install -r requirements.txt
ruff check .
pytest
python src/pipeline.py --salida site
python -m http.server 8000 --directory site
```

Abrir http://localhost:8000 en el navegador.

### Parámetros del pipeline

```bash
python src/pipeline.py --help
```

Para forzar una actualización de los datos:

```bash
python src/pipeline.py --salida site --ttl 0
```

### Automatización

GitHub Actions ejecuta las pruebas en cada pull request y actualiza la página web al integrar cambios en main y semanalmente.

Las salidas incluyen la página HTML, cuatro figuras PNG, un gráfico interactivo Plotly y los archivos CSV del panel y del perfil de calidad.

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
| María José Núñez Collao | Visualizaciones y comunicación | [#4](https://github.com/nathypanes-code/chile-transicion-energetica/pull/4) figura 3 con referencias; [#6](https://github.com/nathypanes-code/chile-transicion-energetica/pull/6) figura 4 con países que mejoran. Revisión de [#2](https://github.com/nathypanes-code/chile-transicion-energetica/pull/2) |
| Mónica Panes Martínez | Transformación, pruebas y pipeline | Completar con enlaces reales |

Cada integrante debe tener 6 commits propios Conventional Commits, 2 PR propios integrados vinculados a issues asignados y 2 revisiones de PR ajenos con aprobación y comentario sustantivo, desde 01-12-2026. No se certifican contribuciones hasta revisar el historial real. Todos los cambios deben entrar por PR con una aprobación en main protegida.

**Origen y uso de IA:** se reutilizan procedimientos del notebook Entrega 1 del Grupo 4 (DPL1056, 2026), especialmente API WDI, caché, universo de países, validación de rangos, panel y mediana. Se utilizó ChatGPT (OpenAI, 2026) como apoyo para reformular preguntas, modularizar el código, diseñar visualizaciones, proponer pruebas y workflow, redactar documentación y revisar consistencia. Para los PR #4 y #6 (figuras 3 y 4) se usó Claude Code (Anthropic, 2026) para proponer y escribir los cambios de las figuras y la prueba `tests/test_figuras.py`; los commits lo declaran con la línea `Co-Authored-By`. Las figuras resultantes se revisaron visualmente y con `pytest` antes de abrir cada PR. El equipo debe revisar, ejecutar, validar los resultados y comprender el código antes de publicar. Las contribuciones y la revisión se registran con las cuentas personales reales. Ratificar la licencia MIT del código con el equipo y documentar otros materiales de terceros y su licencia cuando corresponda.

**Antes de la entrega:** completar URL de repositorio/página/Release, comprobar Actions y el sitio, sustituir contribuciones propuestas por información real, crear etiqueta anotada y Release. Los resultados efectivos y el historial no pueden suplirse con capturas o números inventados.
