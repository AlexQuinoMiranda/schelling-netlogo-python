from pathlib import Path
import pandas as pd

ruta_csv = Path("/Users/alex/Desktop/trafico_ns/nagel barrido_ns-table.csv")
if not ruta_csv.exists():
  raise FileNotFoundError(f"No se encontró el archivo: {ruta_csv}")

df = pd.read_csv(ruta_csv, skiprows=6)
print("Columnas detectadas:", list(df.columns))

# Resumen general por combinación de parámetros (todas las corridas y ticks)
resumen_general = df.groupby(
    ["velocidad_maxima", "num_coches", "p_frenado"], as_index=False
).agg(
    densidad_prom=("densidad", "mean"),
    velocidad_prom=("velocidad_promedio", "mean"),
    flujo_prom=("flujo_vehicular", "mean"),
)

print("\n=== PROMEDIOS GENERALES POR COMBINACIÓN ===")
print(resumen_general.to_string(index=False))

# Estado final de cada corrida (último tick registrado por [run number])
estado_final = df.sort_values("[step]").groupby("[run number]", as_index=False).last()

resumen_final = estado_final.groupby(
    ["velocidad_maxima", "num_coches", "p_frenado"], as_index=False
).agg(
    densidad_final_prom=("densidad", "mean"),
    velocidad_final_prom=("velocidad_promedio", "mean"),
    flujo_final_prom=("flujo_vehicular", "mean"),
)

print("\n=== PROMEDIOS EN EL ESTADO FINAL DE CADA CORRIDA ===")
print(resumen_final.to_string(index=False))

# Mejor configuración según mayor flujo vehicular promedio
mejor_flujo = resumen_general.sort_values(by="flujo_prom", ascending=False).iloc[0]
print("\n>>> MAYOR FLUJO VEHICULAR PROMEDIO <<<")
print(f"velocidad_maxima: {mejor_flujo['velocidad_maxima']}")
print(f"num_coches: {mejor_flujo['num_coches']}")
print(f"p_frenado: {mejor_flujo['p_frenado']}")
print(f"flujo_prom: {mejor_flujo['flujo_prom']:.4f}")
print(f"velocidad_prom: {mejor_flujo['velocidad_prom']:.4f}")
print(f"densidad_prom: {mejor_flujo['densidad_prom']:.4f}")