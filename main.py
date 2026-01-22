import pandas as pd

file_name='prueba.xlsx'
# Leer el archivo

raw = pd.read_excel(file_name, "Mail S3")
print(raw.head(30))

utm_col_index = None
meta_col_index = None

for col in raw.columns:
    if raw[col].astype(str).str.contains("http", na=False).any():
        utm_col_index = col
        break

print(utm_col_index)
if utm_col_index is None:
    raise ValueError("❌ No se encontró columna UTM")

print("Columna UTM:", utm_col_index)

data_start_row = raw[raw[utm_col_index].astype(str).str.contains("http", na=False)].index[0]
print("Datos comienzan en fila:", data_start_row)

df = raw.loc[data_start_row:, [
    utm_col_index ,  # Metadata
    utm_col_index ,  # Sección
    utm_col_index       # UTM
]]

df.columns = ["METADATA", "SECCION", "UTM_FINAL"]
df = df.reset_index(drop=True)

if df["UTM_FINAL"].isna().any():
    print("⚠️ Hay filas sin UTM")