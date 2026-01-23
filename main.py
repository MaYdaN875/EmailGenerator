import pandas as pd

file_name = 'prueba.xlsx'
# Leer el archivo
COL_METADATA = 1
COL_SECCION = 3
COL_URL = 5
COL_URL_FULL = 6
COL_UTM = 18

raw = pd.read_excel(file_name, "Mail S3")

COL_METADATA = 1
COL_SECCION  = 3
COL_URL      = 5
COL_URL_FULL = 6
COL_UTM      = 18

utm_series = raw.iloc[:, COL_UTM].astype(str)

# Detectar inicio del bloque
start_row = utm_series.str.contains("http", na=False).idxmax()

# Detectar fin del bloque (5 filas seguidas vacías)
empty_streak = 0
end_row = start_row

for i in range(start_row, len(utm_series)):
    value = utm_series.iloc[i]

    if pd.isna(value) or str(value).strip() == "":
        empty_streak += 1
        if empty_streak >= 5:
            end_row = i - 5
            break
    else:
        empty_streak = 0
        end_row = i

print(f"Bloque de datos: filas {start_row} a {end_row}")

# Extraer datos
data = raw.iloc[start_row:end_row + 1, [
    COL_METADATA,
    COL_SECCION,
    COL_URL,
    COL_URL_FULL,
    COL_UTM
]].copy()

data.columns = [
    "metadata",
    "seccion",
    "url",
    "url_completa",
    "utm_final"
]

# 🔑 Propagar la sección hacia abajo
data["seccion"] = data["seccion"].ffill()

# Limpieza básica
data = data[data["utm_final"].notna()]
data = data[data["metadata"].notna()]

data = data.reset_index(drop=True)

print(data)


def parse_metadata(metadata):
    return {
        "alt": str(metadata).strip()
    }

import json

email_json = {
    "sections": {}
}

for _, row in data.iterrows():
    section = row["seccion"]

    if section not in email_json["sections"]:
        email_json["sections"][section] = []

    item = {
        "alt": row["metadata"],
        "url": row["url_completa"],
        "utm": row["utm_final"]
    }

    email_json["sections"][section].append(item)

# Ver resultado
print(json.dumps(email_json, indent=2, ensure_ascii=False))
