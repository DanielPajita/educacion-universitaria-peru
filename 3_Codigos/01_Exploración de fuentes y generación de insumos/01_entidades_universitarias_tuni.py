# Crear insumo de universidades en Portal TUNI


# Paquetes
from pathlib import Path
from IPython.display import display
import unicodedata
import pandas as pd
import pyreadstat
import matplotlib.pyplot as plt
import seaborn as sns


# Rutas
PROYECTO = Path(r"D:\Daniel_Pajita\1_Proyectos\Research\Educacion\educacion-universitaria-peru")
BASES_TUNI = Path(r"E:\BD\SUNEDU\TUNI\corte_16092026")
SALIDA = PROYECTO / "2_Datos" / "Correspondencias_entre_clasificaciones"
archivo_oferta = BASES_TUNI / "7_oferta" / "institucional.txt"







