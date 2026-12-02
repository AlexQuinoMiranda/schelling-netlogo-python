from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Ubicar el CSV en la misma carpeta que este script
carpeta_actual = Path(__file__).parent
archivo_csv = carpeta_actual / "resultados_schelling.csv"

# BehaviorSpace agrega líneas de encabezado antes de "[run number]".
# Detectamos la fila exacta donde empiezan los nombres de columna.
with archivo_csv.open("r", encoding="utf-8") as f:
  lines = f.readlines()

header_idx = next(i for i, line in enumerate(lines) if "[run number]" in line)
df = pd.read_csv(archivo_csv, skiprows=header_idx)

# Identificar columnas clave
col_umbral = "umbral_similitud"
col_sim = next(
    (
        c
        for c in df.columns
        if "similitud_promedio" in c or "%_similitud_real" in c
    ),
    None,
)
col_ticks = next(c for c in df.columns if c.strip() == "ticks")

if col_sim is None:
  raise KeyError(
      f"No se encontró la columna de similitud. Columnas disponibles: {list(df.columns)}"
  )

# Agrupar por umbral (30 réplicas por nivel) y calcular media y desviación estándar
resumen = (
    df.groupby(col_umbral)
    .agg(
        sim_media=(col_sim, "mean"),
        sim_std=(col_sim, "std"),
        ticks_media=(col_ticks, "mean"),
        ticks_std=(col_ticks, "std"),
    )
    .reset_index()
)

print(resumen.to_string(index=False))

# Gráfica 1: umbral_similitud vs similitud real promedio con barras de error y recta y = x
plt.figure(figsize=(8, 5))
plt.errorbar(
    resumen[col_umbral],
    resumen["sim_media"],
    yerr=resumen["sim_std"],
    fmt="o-",
    capsize=4,
    label="Similitud real promedio (±1 DE)",
)
plt.plot(
    resumen[col_umbral],
    resumen[col_umbral],
    "--",
    color="gray",
    label="Referencia y = x",
)
plt.title("Umbral de similitud vs. Similitud real promedio")
plt.xlabel("umbral_similitud (%)")
plt.ylabel("Similitud real promedio (%)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta_actual / "grafica_1_similitud.png", dpi=300)
plt.show()

# Gráfica 2: umbral_similitud vs ticks promedio de convergencia
plt.figure(figsize=(8, 5))
plt.errorbar(
    resumen[col_umbral],
    resumen["ticks_media"],
    yerr=resumen["ticks_std"],
    fmt="s-",
    capsize=4,
    color="tab:orange",
    label="Ticks promedio (±1 DE)",
)
plt.title("Umbral de similitud vs. Ticks de convergencia")
plt.xlabel("umbral_similitud (%)")
plt.ylabel("Ticks promedio de convergencia")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta_actual / "grafica_2_ticks.png", dpi=300)
plt.show()

"""
RESPUESTAS BREVES A LAS PREGUNTAS:
1. Con un umbral del 30%, la similitud real promedio supera ampliamente el 30%
   (suele ubicarse alrededor del 55%-77% según la semilla/distribución). Difiere tanto
   de la tolerancia individual porque cada agente insatisfecho se muda a una celda
   vacía y deja tras de sí o se suma a agrupaciones donde la fracción de vecinos
   iguales suele ser mayor al mínimo exigido; este bucle de mudanzas amplifica
   la agrupación local (fenómeno emergente).
2. Según la segunda gráfica, el sistema empieza a disparar sus ticks y colapsa
   (alcanzando el límite de 500 ticks sin lograr 100% de felicidad en muchas
   réplicas) a partir de umbrales altos—típicamente entre 60% y 70%–80%—, ya que
   exigir demasiados vecinos iguales reduce drásticamente las ubicaciones válidas
   disponibles para mudarse.
"""
