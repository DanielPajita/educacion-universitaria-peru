# Codificar programas faltantes de las bases  de censos universitarios y TUNI


## Paquetes
from pathlib import Path
import unicodedata
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sentence_transformers import SentenceTransformer
from IPython.display import display



## Función de estandarización
def estandarizar_programa(texto):
    if pd.isna(texto):
        return pd.NA
    texto = unicodedata.normalize("NFD", str(texto).upper())
    texto = "".join(
        caracter if caracter.isalnum() else " "
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    return " ".join(texto.split())



## Carpeta de correspondencias
carpeta = Path(
    r"D:\Daniel_Pajita\1_Proyectos\Research\Educacion\educacion-universitaria-peru\2_Datos\Correspondencias_entre_clasificaciones"
)


## Entrenamiento
df_train = pd.read_csv(carpeta / "BD_tuni_programas_entrenamiento.txt", sep="|", dtype="string", encoding="utf-8-sig",)

## Programas pendientes de clasificación
archivos_prediccion = ["BD_tuni_programas_predicción.txt", "programas_censo1996.txt", "programas_censo2010.txt",]

df_pred = pd.concat(
    [
        pd.read_csv(carpeta / archivo, sep="|", dtype="string", encoding="utf-8-sig",)
        for archivo in archivos_prediccion
    ],
    ignore_index=True,
)

## Conservar originales y estandarizar ambas bases
for df in [df_train, df_pred]:
    # Conservar el nombre antes de estandarizar
    df["nombre_programa_original"] = df["nombre_programa"]

    # Estandarizar el nombre
    df["nombre_programa"] = (df["nombre_programa"].map(estandarizar_programa).astype("string").replace("", pd.NA))

    # Normalizar el nivel para comparación y texto del modelo
    df["nivel_academico_clean"] = (df["nivel_academico"].map(estandarizar_programa).astype("string").replace("", pd.NA).replace({"CARRERA PROFESIONAL": "PREGRADO"}))

# Excluir registros que no permiten identificar programa y nivel
campos_requeridos = ["nombre_programa", "nivel_academico_clean"]

for nombre, df in [
    ("Entrenamiento", df_train),
    ("Predicción", df_pred),
]:
    print(
        f"{nombre}: "
        f"{df[campos_requeridos].isna().any(axis=1).sum():,} "
        "filas sin nombre o nivel"
    )

df_train = df_train.dropna(subset=campos_requeridos).copy()
df_pred = df_pred.dropna(subset=campos_requeridos).copy()



## Revisar conflictos en entrenamiento y eliminar duplicados
claves = ["nivel_academico_clean", "nombre_programa"]
cols_to_copy = ["codigo_grupo_1", "nombre_grupo_1", "codigo_grupo_3", "nombre_grupo_3"]
columnas_codigos = ["codigo_grupo_1", "codigo_grupo_3"]

# Limpiar espacios y reconocer campos vacíos
for columna in cols_to_copy:
    df_train[columna] = (
        df_train[columna]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

if df_train["codigo_grupo_1"].isna().any():
    raise ValueError(
        "Hay filas de entrenamiento sin código de grupo 1."
    )

# Detectar códigos distintos para un mismo programa y nivel
# Un código faltante y uno informado también requieren revisión
conflictos = (df_train.groupby(claves)[columnas_codigos].nunique(dropna=False).gt(1).any(axis=1))

claves_conflictivas = (conflictos[conflictos].reset_index()[claves])

# Identificar las filas correspondientes a claves conflictivas
indice_entrenamiento = pd.MultiIndex.from_frame(df_train[claves])
indice_conflictos = pd.MultiIndex.from_frame(claves_conflictivas)

es_conflictivo = indice_entrenamiento.isin(indice_conflictos)

# Conservar los conflictos para revisión
conflictos_entrenamiento = (df_train.loc[es_conflictivo].copy().sort_values(claves).reset_index(drop=True))

if not conflictos_entrenamiento.empty:
    print(
        "Combinaciones de programa y nivel con conflictos:",
        f"{len(claves_conflictivas):,}",
    )
    print(
        "Filas excluidas del entrenamiento:",
        f"{len(conflictos_entrenamiento):,}",
    )

    with pd.option_context(
        "display.max_rows", None,
        "display.max_colwidth", None,
    ):
        display(
            conflictos_entrenamiento[
                claves
                + ["nombre_programa_original"]
                + cols_to_copy
            ]
        )
else:
    print("No se detectaron conflictos en entrenamiento.")

# Continuar únicamente con referencias sin conflictos
df_train = df_train.loc[~es_conflictivo].copy()

# Con códigos iguales, priorizar las etiquetas más completas
df_train = (
    df_train
    .assign(
        _completitud=lambda df: df[cols_to_copy].notna().sum(axis=1)
    )
    .sort_values(
        "_completitud",
        ascending=False,
        kind="stable",
    )
    .drop_duplicates(subset=claves)
    .drop(columns="_completitud").reset_index(drop=True)
)

# Predicción: una fila por nombre estandarizado y nivel
df_pred = (df_pred.drop_duplicates(subset=claves).reset_index(drop=True))

if df_train.empty or df_pred.empty:
    raise ValueError(
        "Entrenamiento o predicción quedó sin filas."
    )

assert not df_train.duplicated(claves).any()
assert not df_pred.duplicated(claves).any()

print(f"Entrenamiento disponible: {len(df_train):,} programas")
print(f"Predicción: {len(df_pred):,} programas")



## Construir el texto del modelo
for df in [df_train, df_pred]:
    df["texto_modelo"] = (df["nivel_academico_clean"].str.lower() + " | " + df["nombre_programa"].str.lower())


## Cargar el modelo
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


## Crear los embeddings
emb_train = model.encode(df_train["texto_modelo"].tolist(),show_progress_bar=True,normalize_embeddings=True,)
emb_pred = model.encode(df_pred["texto_modelo"].tolist(),show_progress_bar=True,normalize_embeddings=True)


## Buscar el vecino más cercano
nn = NearestNeighbors(n_neighbors=1,metric="cosine",)
nn.fit(emb_train)
dist, idx = nn.kneighbors(emb_pred)
df_pred["match_score"] = 1 - dist.flatten()
df_pred["match_index"] = idx.flatten()


## Incorporar los grupos del programa de referencia
referencias = (df_train.iloc[df_pred["match_index"].to_numpy()].reset_index(drop=True))

for columna in cols_to_copy:
    df_pred[columna] = referencias[columna].to_numpy()

df_pred["nombre_programa_referencia"] = (referencias["nombre_programa"].to_numpy())
df_pred["nivel_academico_referencia"] = (referencias["nivel_academico"].to_numpy())


## Marcar casos para revisión
umbral = 0.75
df_pred["revision_manual"] = (df_pred["match_score"] < umbral).astype(int)

columnas_revision = [
    "nivel_academico",
    "nombre_programa_original",
    "nombre_programa",
    "nombre_programa_referencia",
    "nivel_academico_referencia",
    "match_score",
] + cols_to_copy

display(df_pred.loc[df_pred["revision_manual"].eq(1), columnas_revision,].sort_values("match_score").head(100))
print("Programas marcados para revisión:", f"{df_pred['revision_manual'].sum():,}",)



## Ordenar y exportar
df_pred = (df_pred.sort_values(["nivel_academico", "nombre_programa"],kind="stable",).reset_index(drop=True))
assert not df_pred.duplicated(claves).any()

salida = carpeta / "BD_programas_prediccion_clasificada_embeddings_minilm_1nn.txt"
df_pred.to_csv(salida,sep="|", index=False, encoding="utf-8-sig",)

print(f"Programas exportados: {len(df_pred):,}")
print(f"Archivo: {salida}")