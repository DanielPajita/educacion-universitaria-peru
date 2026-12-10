# Códigos

Esta carpeta reúne los notebooks utilizados para el procesamiento y análisis de la información de los censos universitarios de 1996 y 2010 y de los registros administrativos del portal TUNI 2024-I.

Los notebooks se organizan mediante una numeración inicial que identifica cuatro etapas de trabajo: exploración de fuentes (01), armonización de información (02), preparación de bases de datos (03) y análisis de resultados (04).

Esta numeración identifica etapas metodológicas y no representa necesariamente un orden secuencial de ejecución, ya que algunos notebooks comparten insumos y resultados.


## Contenido

### 01. Exploración de fuentes

| Archivo | Contenido |
|---------|-----------|
| [01_exploracion_poblacion_estudiantil.ipynb](01_exploracion_poblacion_estudiantil.ipynb) | Exploración de los censos universitarios y de los registros de matrícula TUNI. Revisa archivos, identificadores, registros y personas únicas, así como la distribución de la matrícula por departamento y nivel académico. |
| [01_entidades_universitarias_tuni.ipynb](01_entidades_universitarias_tuni.ipynb) | Identificación y caracterización de las entidades universitarias registradas en el portal TUNI. |
| [01_programas_tuni.ipynb](01_programas_tuni.ipynb) | Construcción de un catálogo de programas académicos a partir de los registros TUNI de postulantes, ingresantes, matriculados, egresados y oferta institucional. Consolida denominaciones y clasificaciones disponibles e identifica los programas pendientes de clasificación. |

### 02. Armonización de información

| Archivo | Contenido |
|---------|-----------|
| [02_emparejar_universidades_censos_tuni.ipynb](02_emparejar_universidades_censos_tuni.ipynb) | Establecimiento de correspondencias entre las universidades identificadas en los censos de 1996 y 2010 y las entidades registradas en TUNI. |
| [02_clasificar_programas_embeddings_minilm_1nn.ipynb](02_clasificar_programas_embeddings_minilm_1nn.ipynb) | Clasificación asistida de programas académicos mediante representaciones semánticas de texto generadas con MiniLM y búsqueda del vecino más cercano (1-NN). |
| [02_clasificar_programas_embeddings_xlmroberta_1nn.ipynb](02_clasificar_programas_embeddings_xlmroberta_1nn.ipynb) | Clasificación asistida de programas académicos mediante representaciones semánticas de texto generadas con XLM-RoBERTa y búsqueda del vecino más cercano (1-NN). |
| [02_clasificar_programas_supervisado_xlmroberta.ipynb](02_clasificar_programas_supervisado_xlmroberta.ipynb) | Clasificación de programas académicos mediante un enfoque de aprendizaje supervisado basado en XLM-RoBERTa. |
| [02_clasificar_programas_ajuste.ipynb](02_clasificar_programas_ajuste.ipynb) | Revisión y ajuste de las clasificaciones de programas académicos, incorporación de correcciones manuales y consolidación de las correspondencias utilizadas en las bases de análisis. |

### 03. Preparación de bases de datos

| Archivo | Contenido |
|---------|-----------|
| [03_preparar_censo1996.ipynb](03_preparar_censo1996.ipynb) | Preparación de las bases de pregrado y posgrado del Censo Universitario 1996. Integra módulos, revisa duplicados, selecciona variables e incorpora información institucional y la clasificación de programas académicos para generar bases agregadas. |
| [03_preparar_censo2010.ipynb](03_preparar_censo2010.ipynb) | Preparación de las bases de pregrado y posgrado del Censo Universitario 2010. Revisa identificadores, selecciona y estandariza variables e incorpora las correspondencias institucionales y académicas para generar bases agregadas. |
| [03_preparar_tuni2024.ipynb](03_preparar_tuni2024.ipynb) | Preparación de los registros de matrícula TUNI 2024-I para pregrado y posgrado. Selecciona variables, revisa la situación de licenciamiento de las entidades, consolida registros e incorpora la clasificación de programas académicos. |

### 04. Análisis de resultados

Etapa pendiente de desarrollo, orientada a la construcción de indicadores y al análisis comparativo de la población universitaria de 1996, 2010 y 2024-I.

## Relación entre notebooks

Los notebooks de exploración permiten caracterizar las fuentes de información e identificar las entidades universitarias y los programas académicos.

Los notebooks de armonización establecen correspondencias institucionales y académicas que permiten comparar información procedente de distintas fuentes y periodos.

Los notebooks de preparación generan, en una primera instancia, los insumos necesarios para la armonización y, posteriormente, incorporan las correspondencias obtenidas para construir las bases de análisis.

Finalmente, las bases procesadas sirven de insumo para la construcción de indicadores y el análisis comparativo de las transformaciones de la población universitaria peruana.
