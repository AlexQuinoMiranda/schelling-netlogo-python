from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

carpeta = Path(__file__).parent
nombre_csv = "forrajeo_hormigas forrajeo_evaporacion-table.csv"
ruta_csv = carpeta / nombre_csv

if not ruta_csv.exists():
  candidatos = list(carpeta.glob("*forrajeo_evaporacion*.csv"))
  if candidatos:
    ruta_csv = candidatos[0]
  else:
    raise FileNotFoundError(f"No se encontró el CSV en {carpeta}")

df = pd.read_csv(ruta_csv, skiprows=6)
df["pct_fuente_B"] = 100.0 - df["pct_fuente_A"]

resumen = (
    df.groupby("tasa_evaporacion", as_index=False)
    .agg(
        comida_media=("comida_recolectada", "mean"),
        comida_std=("comida_recolectada", "std"),
        pct_A_media=("pct_fuente_A", "mean"),
        pct_A_std=("pct_fuente_A", "std"),
        pct_B_media=("pct_fuente_B", "mean"),
        pct_B_std=("pct_fuente_B", "std"),
    )
    .sort_values("tasa_evaporacion")
)

print("=== RESUMEN POR TASA DE EVAPORACIÓN ===")
print(resumen.to_string(index=False))

# Gráfica 1: tasa_evaporacion vs comida_recolectada promedio con barras de error
fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.errorbar(
    resumen["tasa_evaporacion"].astype(str),
    resumen["comida_media"],
    yerr=resumen["comida_std"],
    fmt="o-",
    capsize=5,
)
ax1.set_title("Comida recolectada promedio según tasa de evaporación")
ax1.set_xlabel("Tasa de evaporación")
ax1.set_ylabel("Comida recolectada promedio")
ax1.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(carpeta / "grafica1_evaporacion_vs_comida.png", dpi=200)
plt.close()

# Gráfica 2: % explotación Fuente A (cercana) vs Fuente B (lejana)
fig2, ax2 = plt.subplots(figsize=(8, 5))
x = range(len(resumen))
ancho = 0.38
ax2.bar(
    [i - ancho / 2 for i in x],
    resumen["pct_A_media"],
    width=ancho,
    label="Fuente A (cercana)",
)
ax2.bar(
    [i + ancho / 2 for i in x],
    resumen["pct_B_media"],
    width=ancho,
    label="Fuente B (lejana)",
)
ax2.set_xticks(list(x))
ax2.set_xticklabels(resumen["tasa_evaporacion"].astype(str))
ax2.set_title("Explotación Fuente A vs Fuente B según tasa de evaporación")
ax2.set_xlabel("Tasa de evaporación")
ax2.set_ylabel("% de viajes")
ax2.set_ylim(0, 105)
ax2.legend()
ax2.grid(True, axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(carpeta / "grafica2_fuenteA_vs_fuenteB.png", dpi=200)
plt.close()

# 1. Evaporación óptima:
# Maximiza la recolección la tasa intermedia que equilibra persistencia y limpieza de rutas
# (típicamente alrededor de 0.05-0.10 según tus datos). Con 0.01 las feromonas duran
# demasiado y saturan rutas viejas/subóptimas; con 0.50 se borran casi al instante y cuesta
# consolidar caminos estables.
#
# 2. Emergencia del camino más corto:
# La Fuente A está más cerca del nido, por lo que las hormigas completan ciclos de ida y
# vuelta más rápido y refuerzan su rastro con mayor frecuencia antes de que evapore,
# generando retroalimentación positiva sin que nadie conozca coordenadas.

