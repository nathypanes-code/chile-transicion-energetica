# Guía para completar y entregar el Proyecto Integrador DPL1056

**Grupo 4:** Christian Alt Trunce, María José Nuñez Collao, Mónica Panes Martínez.

## 1. Qué entregar

Fecha según consigna: lunes 14-12-2026, 23:59, Blackboard → Evaluaciones → Proyecto Integrador. Defensa: 15-12-2026. Deben entregar tres URL reales: repositorio público, GitHub Pages y Release. Se califica el estado de la etiqueta final más la página publicada, Actions y contribuciones individuales.

**Cambio clave respecto a E1:** no se acepta repetir sus preguntas. Se usa la misma fuente y metodología, con nueva pregunta sobre renovables e intensidad energética. No afirmar que las emisiones, parques ni este nuevo análisis son equivalentes. Si el docente aprobó previamente otra pregunta en el issue, solicitar aprobación del ajuste; no asumir aprobación.

## 2. Preparar el repositorio

1. Descargar y extraer el ZIP. La carpeta proyecto_integrador contiene archivos ocultos (.github, .gitignore y .devcontainer), que deben mantenerse.
2. Revisar si se continuará el repositorio de la E2. Si sí, mantener su historial y crear una rama para integrar estos archivos sin sobrescribir material imprescindible. Si no, crear repositorio público nuevo con nombre como chile-transicion-energetica. La consigna permite ambas alternativas.
3. En GitHub, agregar a los otros dos integrantes como colaboradores y verificar permisos. Usar las cuentas personales de cada uno. No inventar contribuciones previas.
4. Crear/actualizar el issue Propuesta de tema usando el contenido de .github/ISSUE_TEMPLATE/propuesta.md. Revisar disponibilidad y aprobación. Si se cambió de tema respecto a una aprobación anterior, transparentar el cambio al docente.
5. Completar los valores USUARIO y REPOSITORIO en README.md y ratificar entre el equipo la licencia MIT del código; mantener las licencias de datos independientes.
6. Para un repositorio nuevo, si está vacío, crear el commit inicial de estructura y luego configurar la protección de main (dejar evidencia de que los cambios posteriores se integran por PR). Si se continúa E2, conservar la rama protegida y usar un PR. No desactivar la protección para facilitar trabajo.

Ejemplo de integración en un repositorio ya clonado:

```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
cd REPOSITORIO
git switch -c chore/estructura-pi
# Copiar archivos de proyecto_integrador a la raíz del repositorio.
git status
git add .github .devcontainer .gitignore LICENSE README.md requirements.txt pyproject.toml data notebooks
git commit -m "chore: preparar estructura reproducible del proyecto"
git push -u origin chore/estructura-pi
```

Crear el PR desde la interfaz (Compare & pull request); vincular issue con Closes #N; solicitar revisión real, aprobar con comentario sustantivo y fusionar.

## 3. Configurar main y colaboración

Settings → Rules → Rulesets o Settings → Branches → Branch protection rule (según interfaz). Aplicar a main: requerir pull request, al menos 1 aprobación; tras aparecer el workflow, requerir el check test si corresponde. Evitar bypass del equipo. Asignar issues concretos; cada tarea debe tener evidencia. No simular contribuciones ni partir cambios artificialmente para alcanzar cuotas.

División sugerida (a ratificar, no acredita trabajo efectuado):

| Persona | Primera tarea / PR | Segunda tarea / PR |
|---|---|---|
| Christian | Extracción API, caché y trazabilidad | Perfil de calidad y validaciones |
| María José | Figuras comparación y tendencia | Plotly, cuarta figura y accesibilidad |
| Mónica | Pipeline HTML y análisis de resultados | Tests, CI/CD y documentación |

Cada miembro: mínimo 6 commits propios Conventional Commits; 2 PR propios integrados; 2 revisiones de PR ajenos con aprobación y comentario sustantivo, desde el 01-12. Los seis commits deben corresponder a trabajo real. Ejemplos según el trabajo efectivamente realizado: feat: validar respuestas WDI; feat: calcular brecha renovable; fix: conservar fecha real de caché; test: comprobar nulos e inválidos; docs: explicar criterio de cobertura; refactor: separar escritura HTML. No atribuir código generado por IA como contribución sin revisión, modificación y comprensión.

Flujo por tarea:

```bash
git switch main
git pull
git switch -c feat/nombre-de-la-tarea
# Modificar y revisar archivos correspondientes a tu issue.
git add src/datos.py
git commit -m "feat: validar registros de indicadores WDI"
git push -u origin feat/nombre-de-la-tarea
```

En GitHub: crear PR, Closes #número, solicitar review, revisar según resultados de CI, atender observaciones, obtener aprobación e integrar. No realizar push directo a main.

## 4. Ejecución local o Codespaces

Codespaces: Code → Codespaces → Create codespace. Abrir Terminal. Verificar Python 3.12 y ejecutar:

```bash
pip install -r requirements.txt
ruff check .
pytest
python src/pipeline.py --salida site --ttl 0
python -m http.server 8000 --directory site
```

Abrir puerto 8000 en Ports. En local abrir http://localhost:8000. Verificar texto y figuras; Confirmar que la URL de la API se alcanza. Si aparece error de conectividad, no crear una caché ficticia: reintentar en Codespaces. Si hay caché válido anterior, la página lo declara. No continuar si los datos no son suficientes; comprobar logs y fuentes.

## 5. Interpretar los resultados

El código encuentra el último año con cobertura conjunta de los dos indicadores en 16 países; la fecha de ejecución y fecha fuente no son lo mismo. Revisar:
- Calidad: esperados = 16 × años solicitados por indicador; reiterar que faltantes no fueron imputados. Verificar porcentaje de cobertura y atípicos antes de interpretar.
- Figura 1: diferencia en puntos porcentuales entre Chile y mediana de los otros países. La mediana no representa la media regional ponderada.
- Figura 2: cambios de renovables (pp) e intensidad (% relativo). No confundir unidades.
- Figura 3: explorar el año con el slider. Mayor renovable y menor intensidad son las condiciones simultáneas; no inferir causalidad.
- Figura 4: cuadrante superior izquierdo corresponde a aumento renovable y reducción de intensidad. No concluir que la intensidad mide únicamente eficiencia técnica.
- Big Idea: comprobar que el texto de la página corresponde a la evidencia. Si no hay referentes conjuntos, recomendación alternativa.
- Revisar fuentes WDI y atribuciones Tracking SDG 7; confirmar uso académico y no comercial con el docente.

No pegar resultados de E1 en la historia nueva. No inventar cifras para el último año; verificar resultados producidos por la API. En el entorno de preparación no fue posible acceder a la API WDI y no estuvieron disponibles Plotly, pytest ni Ruff; realizar la validación completa en Codespaces.

## 6. Publicación automática

1. GitHub → Settings → Pages → Build and deployment → Source: GitHub Actions.
2. Verificar que el workflow .github/workflows/pipeline.yml esté en main.
3. Ir a Actions → pipeline → Run workflow → main. Si Pages no estaba habilitado al primer push, reejecutar después de configurarlo.
4. Comprobar los jobs test, build y deploy verdes. Abrir el deployment URL. Si se usa una caché previa, conservar la advertencia.
5. Verificar que el HTML y las cuatro figuras carguen, que el gráfico interactivo funcione y que títulos y cifras se correspondan. Revisar en pantalla pequeña.
6. Cada PR ejecuta Ruff y pytest; cada push a main y cada lunes 12:00 UTC se ejecuta el pipeline y despliegue. Una ejecución manual verifica el flujo, pero no equivale a evidencia de una ejecución disparada por cron. Si aún no ocurrió el disparo semanal antes de la entrega, declararlo honestamente.
7. Confirmar tiempo del pipeline inferior a 10 minutos. Revisar los logs.

No se versiona site/ ni data/cache/. El caché de Actions se restaura de ejecuciones anteriores; el workflow fuerza actualización. Si la API falla sin respaldo, no publica datos inventados.

## 7. Crear etiqueta anotada y Release

Después de verificar main, que README esté completo y los PR fusionados:

```bash
git switch main
git pull
git status
git tag -a v1.0.0 -m "Proyecto Integrador DPL1056: versión final"
git push origin v1.0.0
```

Si continúan el repositorio de E2, considerar v2.0.0 u otra versión coherente con su historial; no reutilizar una etiqueta existente. GitHub → Releases → Draft a new release → seleccionar la etiqueta anotada → titular y agregar notas verificadas → Publish release.

Notas propuestas (ajustar a evidencia real):
- Nueva pregunta sobre renovables e intensidad energética.
- Panel WDI reproducible con validación de datos y caché.
- Cuatro visualizaciones, página dinámica y actualización semanal configurada.
- Pruebas y revisión estática: incluir resultados reales.
- Limitaciones: cobertura temporal, unidad nacional, restricciones de fuente.

## 8. README y checklist final

| Criterio | Evidencia que debe verse |
|---|---|
| A1 (10%) | Preguntas, audiencia, licencia, perfil de calidad y reglas de limpieza |
| A2 (12%) | 4 figuras, títulos, fuente, alt, contraste e interactivo |
| A3 (8%) | Big Idea y hallazgos automáticos, recomendación, al menos dos títulos calculados |
| B1 (10%) | Estructura, dependencias fijadas, caché/site ignorados y ejecución Codespaces |
| B2 (15%) | main protegida, issues, 6 commits + 2 PR + 2 revisiones por integrante, tag anotado y Release |
| C1 (12%) | CLI modular, logging, descarga, caché, PNG/HTML y página |
| C2 (8%) | pytest (5 pruebas), Ruff, Actions en PR |
| C3 (15%) | Actions exitosas y página publicada, cron configurado y evidencia real si ya se ejecutó |
| D1 (10%) | 7 apartados README, badge, enlaces y contribuciones reales, uso de IA |

Tres enlaces a Blackboard (sustituir):
- https://github.com/USUARIO/REPOSITORIO
- https://USUARIO.github.io/REPOSITORIO/
- https://github.com/USUARIO/REPOSITORIO/releases/tag/v1.0.0

Mantener repositorio y página públicos hasta recibir calificaciones.

## 9. Defensa técnica, 3 minutos

- 0:00–0:40: audiencia, decisión y nueva pregunta; explicar vínculo con E1.
- 0:40–1:40: narrar dos hallazgos reales de las figuras y recomendación, sin inventar cifras.
- 1:40–2:30: mostrar datos → transformación → figuras → página. Abrir Actions y PR reales.
- 2:30–3:00: calidad, caché, límites y conclusión. Explicar cómo la página seguirá siendo válida ante nueva publicación.

Preparar respuestas: por qué mediana y no media ponderada; motivo del año comparable; diferencia de pp vs %; qué pasa si API cae; por qué no se afirma causalidad; qué prueban tests; cómo se evita push directo en main; cómo se actualizan títulos y Big Idea; qué contribuyó cada persona.
