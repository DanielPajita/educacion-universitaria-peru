# Crear insumo de universidades en Portal TUNI


# Paquetes
from pathlib import Path
from IPython.display import display
import unicodedata
import pandas as pd


# Rutas
PROYECTO = Path(r"D:\Daniel_Pajita\1_Proyectos\Research\Educacion\educacion-universitaria-peru")
BASES_TUNI = Path(r"E:\BD\SUNEDU\TUNI\corte_16092026")
SALIDA = PROYECTO / "2_Datos" / "Correspondencias_entre_clasificaciones"
archivo_oferta = BASES_TUNI / "7_oferta" / "institucional.txt"


# Variables del insumo de entidades
variables_entidad = [
    "codigo_inei",
    "nombre_entidad",
    "tipo_entidad",
    "tipo_autorizacion",
    "tipo_constitucion",
    "tipo_gestion",
    "fecha_entidad",    
]

# Homologar los nombres de las variables
mapeo_columnas = {
    # Oferta institucional
    "ENTIDAD_CODIGO_INEI": "codigo_inei",
    "ENTIDAD_NOMBRE_ENTIDAD": "nombre_entidad",
    "ENTIDAD_TIPO_ENTIDAD": "tipo_entidad",
    "ENTIDAD_TIPO_AUTORIZACION": "tipo_autorizacion",
    "ENTIDAD_TIPO_CONSTITUCION": "tipo_constitucion",
    "ENTIDAD_TIPO_GESTION": "tipo_gestion",
    "ENTIDAD_FECHA_RESOLUCION_ENTIDAD": "fecha_entidad",

    # Postulantes, ingresantes, matriculados y egresados
    "CODIGO_INEI": "codigo_inei",
    "NOMBRE_ENTIDAD": "nombre_entidad",
    "TIPO_ENTIDAD": "tipo_entidad",
    "LICENCIADO": "tipo_autorizacion",
    "LICENCIA": "tipo_autorizacion",
    "TIPO_CONSTITUCION": "tipo_constitucion",
    "TIPO_GESTION": "tipo_gestion",
}


# Leer únicamente las variables de entidades
# Los bloques permiten trabajar con archivos grandes
def leer_entidades(archivo):
    partes = []

    for bloque in pd.read_csv(
        archivo,
        sep="|",
        encoding="cp1252",
        dtype="string",
        keep_default_na=False,
        na_values=["<NULL>"],
        usecols=lambda columna: (
            columna.strip().upper() in mapeo_columnas
        ),
        chunksize=200_000,
    ):
        bloque.columns = bloque.columns.str.strip().str.upper()

        bloque = (
            bloque.rename(columns=mapeo_columnas)
            .reindex(columns=variables_entidad)
        )

        for columna in variables_entidad:
            bloque[columna] = (
                bloque[columna]
                .astype("string")
                .str.strip()
                .replace("", pd.NA)
            )

        partes.append(bloque.drop_duplicates())

    return (
        pd.concat(partes, ignore_index=True)
        .drop_duplicates()
        .reset_index(drop=True)
    )


# Entidades de la oferta institucional
entidades_oferta = leer_entidades(archivo_oferta)

entidades_oferta["fuente"] = "Oferta"
entidades_oferta["anio_archivo"] = pd.NA
entidades_oferta["semestre_archivo"] = pd.NA
entidades_oferta["periodo_archivo"] = "Oferta al corte"
entidades_oferta["archivo_origen"] = archivo_oferta.name
entidades_oferta["fecha_corte"] = "2026-09-16"

print(
    "Oferta:",
    len(entidades_oferta),
    "combinaciones únicas de características",
)

display(entidades_oferta.head())



# Entidades de postulantes, ingresantes, matriculados y egresados
fuentes = [
    ("Postulantes", "1_postulantes", "postulante_*.txt"),
    ("Ingresantes", "2_ingresantes", "ingresante_*.txt"),
    ("Matriculados", "3_matriculados", "matriculado_*.txt"),
    ("Egresados", "4_egresados", "egresado_*.txt"),
]

bases_entidades = [entidades_oferta]

for fuente, subcarpeta, patron in fuentes:
    archivos = sorted((BASES_TUNI / subcarpeta).glob(patron))

    for archivo in archivos:
        entidades_archivo = leer_entidades(archivo)

        partes_nombre = archivo.stem.split("_")
        anio = int(partes_nombre[1])

        semestre = (
            partes_nombre[2]
            if fuente == "Matriculados"
            else pd.NA
        )

        periodo = (
            f"{anio}-{semestre}"
            if fuente == "Matriculados"
            else str(anio)
        )

        entidades_archivo["fuente"] = fuente
        entidades_archivo["anio_archivo"] = anio
        entidades_archivo["semestre_archivo"] = semestre
        entidades_archivo["periodo_archivo"] = periodo
        entidades_archivo["archivo_origen"] = archivo.name
        entidades_archivo["fecha_corte"] = "2026-09-16"

        bases_entidades.append(entidades_archivo)

        print(
            archivo.name,
            ":",
            len(entidades_archivo),
            "combinaciones únicas",
        )


# Entidades de graduados nacionales: 2020-2025
columnas_graduados = {
    "CODIGO_ENTIDAD": "codigo_entidad",
    "NOMBRE_ENTIDAD": "nombre_entidad",
    "TIPO_ENTIDAD": "tipo_entidad",
    "TIPO_AUTORIZACION": "tipo_autorizacion",
    "TIPO_CONSTITUCION": "tipo_constitucion",
    "TIPO_GESTION": "tipo_gestion",
    "ESTADO_LICENCIAMIENTO": "estado_licenciamiento",
}

bases_graduados = []

for anio in range(2020, 2026):
    archivo = (BASES_TUNI / "5_graduados" / f"GYT_Nacionales_{anio}.txt")

    partes = []

    for bloque in pd.read_csv(
        archivo,
        sep="|",
        encoding="cp1252",
        dtype="string",
        keep_default_na=False,
        na_values=["<NULL>"],
        usecols=list(columnas_graduados),
        chunksize=200_000,
    ):
        bloque = bloque.rename(columns=columnas_graduados)

        for columna in bloque.columns:
            bloque[columna] = (
                bloque[columna].str.strip().replace("", pd.NA)
            )

        partes.append(bloque.drop_duplicates())

    entidades_archivo = (
        pd.concat(partes, ignore_index=True)
        .drop_duplicates()
        .reset_index(drop=True)
    )

    entidades_archivo["fuente"] = "Graduados nacionales"
    entidades_archivo["anio_archivo"] = anio
    entidades_archivo["semestre_archivo"] = pd.NA
    entidades_archivo["periodo_archivo"] = str(anio)
    entidades_archivo["archivo_origen"] = archivo.name
    entidades_archivo["fecha_corte"] = "2026-09-16"

    bases_graduados.append(entidades_archivo)

    print(archivo.name, ":", len(entidades_archivo), "combinaciones únicas",)

entidades_graduados = pd.concat(bases_graduados, ignore_index=True,)


# Preparar los nombres para buscar la correspondencia con el INEI
def normalizar_nombre_entidad(texto):
    if pd.isna(texto):
        return pd.NA

    texto = unicodedata.normalize("NFD", str(texto).upper())

    texto = "".join(
        caracter if caracter.isalnum() else " "
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    return " ".join(texto.split())


referencia_entidades = (
    pd.concat(bases_entidades, ignore_index=True)
    [["codigo_inei", "nombre_entidad"]].drop_duplicates().copy()
)
referencia_entidades["nombre_busqueda"] = (referencia_entidades["nombre_entidad"].map(normalizar_nombre_entidad))

# Utilizar solamente nombres asociados a un único código INEI
referencia_codigos = (referencia_entidades[["nombre_busqueda", "codigo_inei"]].dropna().drop_duplicates())

nombres_univocos = (
    referencia_codigos.groupby("nombre_busqueda")["codigo_inei"]
    .nunique()
    .loc[lambda serie: serie.eq(1)]
    .index
)

referencia_codigos = (
    referencia_codigos.loc[
        referencia_codigos["nombre_busqueda"].isin(nombres_univocos)
    ]
    .drop_duplicates("nombre_busqueda")
)

entidades_graduados["nombre_busqueda"] = (
    entidades_graduados["nombre_entidad"]
    .map(normalizar_nombre_entidad)
)

entidades_graduados = entidades_graduados.merge(
    referencia_codigos,
    on="nombre_busqueda",
    how="left",
)


# Extender la correspondencia a otras denominaciones del mismo código
correspondencia = (entidades_graduados[["codigo_entidad", "codigo_inei"]].dropna().drop_duplicates())

codigos_univocos = (
    correspondencia.groupby("codigo_entidad")["codigo_inei"]
    .nunique().loc[lambda serie: serie.eq(1)].index
)

correspondencia = (
    correspondencia.loc[
        correspondencia["codigo_entidad"].isin(codigos_univocos)
    ]
    .drop_duplicates("codigo_entidad").set_index("codigo_entidad")["codigo_inei"]
)

entidades_graduados["codigo_inei"] = (
    entidades_graduados["codigo_inei"].fillna(
        entidades_graduados["codigo_entidad"].map(correspondencia)
    )
)

entidades_graduados = entidades_graduados.drop(columns="nombre_busqueda")


# Revisar las entidades que todavía no tienen correspondencia INEI
sin_correspondencia = (
    entidades_graduados.loc[
        entidades_graduados["codigo_inei"].isna(),
        ["codigo_entidad", "nombre_entidad"],
    ]
    .drop_duplicates().sort_values(["codigo_entidad", "nombre_entidad"])
)

print(
    "Entidades sin correspondencia INEI:",
    len(sin_correspondencia),
)

display(sin_correspondencia)


# Incorporar Graduados a la consolidación
bases_entidades.append(entidades_graduados)



# Historial de características observadas por fuente y periodo
historial_entidades = (
    pd.concat(bases_entidades, ignore_index=True)
    .drop_duplicates()
    .reset_index(drop=True)
)

historial_entidades["anio_archivo"] = (
    historial_entidades["anio_archivo"].astype("Int64")
)

historial_entidades = historial_entidades.sort_values(
    [
        "codigo_inei",
        "anio_archivo",
        "semestre_archivo",
        "fuente",
        "nombre_entidad",
    ],
    na_position="last",
).reset_index(drop=True)


# Completar la constitución de las entidades públicas
historial_entidades.loc[
    historial_entidades["tipo_gestion"].eq("Público")
    & (
        historial_entidades["tipo_constitucion"].isna()
        | historial_entidades["tipo_constitucion"].eq("")
    ),
    "tipo_constitucion",
] = "Público"


# Estandarizar los nombres de entidades y conservar el original
def estandarizar_entidad(texto):
    if pd.isna(texto):
        return pd.NA

    texto = unicodedata.normalize("NFD", str(texto).upper())

    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = "".join(
        caracter if caracter.isalnum() else " "
        for caracter in texto
    )

    return " ".join(texto.split())


historial_entidades["nombre_entidad_original"] = (
    historial_entidades["nombre_entidad"].copy()
)

historial_entidades["nombre_entidad"] = (
    historial_entidades["nombre_entidad_original"]
    .map(estandarizar_entidad)
)


# Completar fechas entre registros de la misma universidad
historial_entidades["fecha_entidad"] = (
    historial_entidades["fecha_entidad"]
    .astype("string")
    .str.strip()
    .replace("", pd.NA)
)

# Corregir fechas de entidades universitarias
# Universidad Privada de Trujillo
historial_entidades.loc[
    historial_entidades["codigo_inei"].eq("260000090")
    & historial_entidades["fecha_entidad"].eq("06/10/2011"),
    "fecha_entidad",
] = "11/10/2006"


def obtener_fecha_informada(fechas):
    fechas = fechas.dropna().drop_duplicates()

    return fechas.iloc[0] if len(fechas) == 1 else pd.NA


# Extender la fecha cuando coincide el nombre o el código INEI
while True:
    vacios_antes = historial_entidades["fecha_entidad"].isna().sum()

    for clave in ["nombre_entidad", "codigo_inei"]:
        tiene_clave = (
            historial_entidades[clave].notna()
            & historial_entidades[clave]
            .astype("string")
            .str.strip()
            .ne("")
        )

        fechas = (
            historial_entidades.loc[tiene_clave]
            .groupby(clave)["fecha_entidad"]
            .transform(obtener_fecha_informada)
        )

        historial_entidades.loc[tiene_clave, "fecha_entidad"] = (
            historial_entidades.loc[tiene_clave, "fecha_entidad"]
            .fillna(fechas)
        )

    vacios_despues = historial_entidades["fecha_entidad"].isna().sum()

    if vacios_despues == vacios_antes:
        break


# Eliminar filas que quedaron idénticas después de los ajustes
historial_entidades = (
    historial_entidades
    .drop_duplicates()
    .reset_index(drop=True)
)


# Catálogo por nombre y código INEI
# Priorizar constitución informada y luego fecha informada
catalogo_entidades = (
    historial_entidades[
        variables_entidad + ["nombre_entidad_original"]
    ]
    .drop_duplicates()
    .assign(
        tiene_constitucion=lambda df: (
            df["tipo_constitucion"]
            .astype("string")
            .fillna("")
            .str.strip()
            .ne("")
        ),
        tiene_fecha=lambda df: (
            df["fecha_entidad"].notna()
        ),
    )
    .sort_values(
        [
            "nombre_entidad",
            "codigo_inei",
            "tiene_constitucion",
            "tiene_fecha",
        ],
        ascending=[True, True, False, False],
        na_position="last",
        kind="stable",
    )
    .drop_duplicates(
        subset=["nombre_entidad", "codigo_inei"],
        keep="first",
    )
    .drop(columns=["tiene_constitucion", "tiene_fecha"])
    .reset_index(drop=True)
)



# Resumen de variaciones por código INEI
resumen_entidades = (
    historial_entidades.loc[
    historial_entidades["codigo_inei"].notna(),
    variables_entidad,
    ]
    .drop_duplicates()
    .groupby("codigo_inei", dropna=False)
    .agg(
        combinaciones=("nombre_entidad", "size"),
        nombres_distintos=("nombre_entidad", "nunique"),
        tipos_entidad=("tipo_entidad", "nunique"),
        autorizaciones=("tipo_autorizacion", "nunique"),
        constituciones=("tipo_constitucion", "nunique"),
        tipos_gestion=("tipo_gestion", "nunique"),
    )
    .reset_index()
)

entidades_con_variaciones = (
    resumen_entidades.loc[
        resumen_entidades["combinaciones"].gt(1)
    ]
    .sort_values(
        ["nombres_distintos", "combinaciones"],
        ascending=False,
    )
)

display(entidades_con_variaciones)


# Mostrar el historial de las entidades con distintas denominaciones
codigos_con_varios_nombres = resumen_entidades.loc[
    resumen_entidades["nombres_distintos"].gt(1),
    "codigo_inei",
]

display(
    historial_entidades.loc[
        historial_entidades["codigo_inei"].isin(
            codigos_con_varios_nombres
        )
    ]
)


# Consultar las denominaciones y características de una entidad
codigo_consulta = "260000061"

display(
    historial_entidades.loc[
        historial_entidades["codigo_inei"].eq(codigo_consulta),
        variables_entidad + [
            "codigo_entidad",
            "estado_licenciamiento",
            "fuente",
            "periodo_archivo",
            "archivo_origen",
            "fecha_corte",
        ],
    ]
)



# Completar manualmente las fechas de universidades y escuelas de posgrado
fechas_manuales = pd.DataFrame(
    [
        # Universidades: creación o autorización inicial
        ("GRUPO EDUCATIVO UNIVERSIDAD PRIVADA DE ICA S A C", "19/03/1997"),
        ("UNIVERSIDAD ALAS PERUANAS S A", "26/04/1996"),
        ("UNIVERSIDAD ANDINA NESTOR CACERES VELASQUEZ", "28/12/1983"),
        ("UNIVERSIDAD AUTONOMA SAN FRANCISCO S A C", "08/04/2010"),
        ("UNIVERSIDAD CIENCIAS DE LA SALUD S A C", "15/03/2010"),
        ("UNIVERSIDAD CIENTIFICA DEL PERU", "29/05/1990"),
        ("UNIVERSIDAD DE AYACUCHO FEDERICO FROEBEL S A C", "24/03/2010"),
        ("UNIVERSIDAD DE LAMBAYEQUE S A C", "14/01/2010"),
        ("UNIVERSIDAD GLOBAL DEL CUSCO S A C", "25/07/2012"),
        ("UNIVERSIDAD INCA GARCILASO DE LA VEGA ASOCIACION CIVIL", "21/12/1964"),
        ("UNIVERSIDAD LATINOAMERICANA CIMA S A C", "22/09/2011"),
        ("UNIVERSIDAD MARITIMA DEL PERU S A C", "25/07/2012"),
        ("UNIVERSIDAD PARTICULAR DE CHICLAYO", "11/01/1985"),
        ("UNIVERSIDAD PERUANA AUSTRAL DEL CUSCO S A C", "08/04/2010"),
        ("UNIVERSIDAD PERUANA DE ARTE ORVAL S A C", "29/01/2010"),
        ("UNIVERSIDAD PERUANA DE CIENCIAS E INFORMATICA S A C", "19/07/2002"),
        ("UNIVERSIDAD PERUANA DE INTEGRACION GLOBAL S A C", "29/03/2007"),
        ("UNIVERSIDAD PERUANA DE INVESTIGACION Y NEGOCIOS S A C", "08/04/2010"),
        ("UNIVERSIDAD PERUANA DEL ORIENTE S A C", "15/12/2006"),
        ("UNIVERSIDAD PERUANA SANTO TOMAS DE AQUINO DE CIENCIA E INTEGRACION S A C", "25/07/2012"),
        ("UNIVERSIDAD PERUANA SIMON BOLIVAR S A C", "25/10/2006"),
        ("UNIVERSIDAD POLITECNICA AMAZONICA S A C", "22/12/2011"),
        ("UNIVERSIDAD PRIVADA ANTONIO GUILLERMO URRELO S A C", "19/11/1998"),
        ("UNIVERSIDAD PRIVADA ARZOBISPO LOAYZA S A C", "12/03/2009"),
        ("UNIVERSIDAD PRIVADA AUTONOMA DEL SUR S A C", "06/10/2011"),
        ("UNIVERSIDAD PRIVADA DE LA SELVA PERUANA S A C", "15/03/2010"),
        ("UNIVERSIDAD PRIVADA DE PUCALLPA S A C", "15/03/2005"),
        ("UNIVERSIDAD PRIVADA JUAN MEJIA BACA S A C", "19/12/2008"),
        ("UNIVERSIDAD PRIVADA JUAN PABLO II S A C", "08/04/2010"),
        ("UNIVERSIDAD PRIVADA LEONARDO DA VINCI S A C", "08/04/2010"),
        ("UNIVERSIDAD PRIVADA LIDER PERUANA S A C", "25/07/2012"),
        ("UNIVERSIDAD PRIVADA SAN CARLOS S A C", "25/10/2006"),
        ("UNIVERSIDAD PRIVADA SERGIO BERNALES S A", "26/07/2002"),
        ("UNIVERSIDAD PRIVADA TELESUP S A C", "19/02/2004"),
        ("UNIVERSIDAD SAN ANDRES S A C", "08/04/2010"),
        ("UNIVERSIDAD SAN PEDRO", "25/06/1988"),
        ("UNIVERSIDAD SANTO DOMINGO DE GUZMAN S A C", "25/07/2012"),

        # Reconocimiento como universidades mediante Ley 30220
        # Estas fechas no representan su fundación histórica
        ("UNIVERSIDAD SEMINARIO BIBLICO ANDINO", "09/07/2014"),
        ("UNIVERSIDAD SEMINARIO EVANGELICO DE LIMA", "09/07/2014"),

        # Escuelas de posgrado: autorización provisional
        ("ESCUELA DE POSTGRADO NEUMANN S A C", "25/07/2012"),
        ("ESCUELA DE POSTGRADO SAN FRANCISCO XAVIER ESCUELA DE NEGOCIOS SFX S A C", "12/08/2011"),
        ("ESCUELA INTERNACIONAL DE POSGRADO S A C", "08/04/2010"),
    ],
    columns=["nombre_entidad", "fecha_entidad_manual"],
).astype("string")

fechas_manuales["nombre_entidad"] = (
    fechas_manuales["nombre_entidad"].map(estandarizar_entidad)
)

fechas_por_nombre = fechas_manuales.set_index(
    "nombre_entidad"
)["fecha_entidad_manual"]


# Aplicar al catálogo y al historial, conservando las fechas informadas
for nombre_base, datos in [
    ("Catálogo", catalogo_entidades),
    ("Historial", historial_entidades),
]:
    datos["fecha_entidad"] = (
        datos["fecha_entidad"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    fecha_propuesta = datos["nombre_entidad"].map(fechas_por_nombre)

    completar = (
        datos["tipo_entidad"].isin(
            ["Universidad", "Escuela de Posgrado"]
        )
        & datos["fecha_entidad"].isna()
        & fecha_propuesta.notna()
    )

    datos.loc[completar, "fecha_entidad"] = (
        fecha_propuesta.loc[completar]
    )

    print(
        nombre_base,
        "— registros con fecha completada:",
        completar.sum(),
    )


# Revisar si quedan universidades o escuelas de posgrado sin fecha
display(
    catalogo_entidades.loc[
        catalogo_entidades["tipo_entidad"].isin(
            ["Universidad", "Escuela de Posgrado"]
        )
        & catalogo_entidades["fecha_entidad"].isna(),
        [
            "codigo_inei",
            "nombre_entidad",
            "tipo_entidad",
            "fecha_entidad",
        ],
    ]
)


## Verificar la corrección de la Universidad Privada de Trujillo
codigo_consulta = "260000090"

for nombre_base, datos in [
    ("Catálogo", catalogo_entidades),
    ("Historial", historial_entidades),
]:
    print(f"\nVerificación: {nombre_base}")

    print(
        datos.loc[
            datos["codigo_inei"].eq(codigo_consulta),
            ["codigo_inei", "nombre_entidad", "fecha_entidad"],
        ].drop_duplicates().to_string(index=False)
    )
    
    
    
## Exportar el catálogo y el historial de entidades
catalogo_entidades.to_csv(
    SALIDA / "BD_tuni_entidades.txt",
    sep="|",
    index=False,
    encoding="utf-8-sig",
)

historial_entidades.to_csv(
    SALIDA / "BD_tuni_entidades_historial.txt",
    sep="|",
    index=False,
    encoding="utf-8-sig",
)