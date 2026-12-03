from pathlib import Path
import pandas as pd

ruta_csv = Path(
    "/Users/alex/Desktop/simnetlogo/incendio_forestal.nlogo"
    " umbral_incendio-table.csv"
)
if not ruta_csv.exists():
  raise FileNotFoundError(f"No se encontró el archivo: {ruta_csv}")

df = pd.read_csv(ruta_csv, skiprows=6)
print("Columnas detectadas:", list(df.columns))

col_quemados = "count patches with [pcolor = black]"
col_pct = "(count patches with [pcolor = black] / count patches) * 100"

resumen = df.groupby("probabilidad_propagacion", as_index=False).agg(
    quemados_prom=(col_quemados, "mean"),
    pct_quemado_prom=(col_pct, "mean"),
    pct_quemado_max=(col_pct, "max"),
)

print("\n=== RESUMEN POR PROBABILIDAD DE PROPAGACIÓN ===")
print(resumen.to_string(index=False))

candidatos = resumen[resumen["pct_quemado_prom"] >= 50.0]
if not candidatos.empty:
  umbral = candidatos.iloc[0]
  print(
      "\n>>> UMBRAL CRÍTICO ESTIMADO (PROMEDIO >= 50% QUEMADO) <<<"
  )
  print(f"probabilidad_propagacion: {umbral['probabilidad_propagacion']}")
  print(f"% bosque quemado promedio: {umbral['pct_quemado_prom']:.2f}%")

  