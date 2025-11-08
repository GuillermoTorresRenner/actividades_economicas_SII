import re
import pandas as pd
import os
import json

# Lee el CSV sin header, manteniendo los strings tal cual (sin convertir en NaN)
df = pd.read_csv("codigos_sii.csv", header=None, dtype=str, keep_default_na=False, na_filter=False)

# helpers
def norm(s):
    if s is None:
        return ""
    s = str(s)
    # reemplaza múltiples espacios y saltos de línea por uno
    s = re.sub(r"\s+", " ", s)
    return s.strip()

rubros = []
industrias = []
actividades = []

rubro_id = 0
industria_id = 0
actividad_id = 0

# mapas para evitar duplicados: nombre normalizado -> id
rubro_map = {}
industria_map = {}  # key: (rubro_id, industria_nombre) -> industria_id

current_rubro_id = None
current_industria_id = None

for idx, row in df.iterrows():
    vals = [norm(x) for x in row.tolist()]
    # extraer valores no vacíos
    non_empty = [v for v in vals if v != ""]

    # detectar rubro: todas las celdas (no vacías) son iguales
    if non_empty and len(set(non_empty)) == 1 and len(non_empty) >= 1:
        name = non_empty[0]
        # evitar interpretar filas que solo digan 'Código' (aunque no debería ocurrir)
        if name.lower() == 'código':
            continue
        if name not in rubro_map:
            rubro_id += 1
            rubro_map[name] = rubro_id
            rubros.append({'rubro_id': rubro_id, 'nombre': name})
        current_rubro_id = rubro_map[name]
        # reset current industria when rubro cambia
        current_industria_id = None
        continue

    # detectar fila de cabecera de industria: primera columna es 'Código' y segunda columna tiene el nombre
    if vals and vals[0].lower() == 'código' and len(vals) > 1 and vals[1] != "":
        industria_nombre = vals[1]
        if current_rubro_id is None:
            # si no hay rubro actual, creamos uno 'Sin rubro' para no perder datos
            fallback = 'Sin rubro'
            if fallback not in rubro_map:
                rubro_id += 1
                rubro_map[fallback] = rubro_id
                rubros.append({'rubro_id': rubro_id, 'nombre': fallback})
            current_rubro_id = rubro_map[fallback]
        key = (current_rubro_id, industria_nombre)
        if key not in industria_map:
            industria_id += 1
            industria_map[key] = industria_id
            industrias.append({'industria_id': industria_id, 'nombre': industria_nombre, 'rubro_id': current_rubro_id})
        current_industria_id = industria_map[key]
        continue

    # detectar actividad: primera columna es un código numérico
    if vals and re.fullmatch(r"\d+", vals[0]):
        codigo = vals[0]
        nombre = vals[1] if len(vals) > 1 else ''
        if current_industria_id is None:
            # intentar asignar a una industria genérica bajo el rubro actual
            if current_rubro_id is None:
                fallback = 'Sin rubro'
                if fallback not in rubro_map:
                    rubro_id += 1
                    rubro_map[fallback] = rubro_id
                    rubros.append({'rubro_id': rubro_id, 'nombre': fallback})
                current_rubro_id = rubro_map[fallback]
            # crear industria genérica si no existe
            gen_name = 'Sin industria'
            key = (current_rubro_id, gen_name)
            if key not in industria_map:
                industria_id += 1
                industria_map[key] = industria_id
                industrias.append({'industria_id': industria_id, 'nombre': gen_name, 'rubro_id': current_rubro_id})
            current_industria_id = industria_map[key]

        actividad_id += 1
        actividades.append({
            'actividad_id': actividad_id,
            'codigo': codigo,
            'nombre': nombre,
            'industria_id': current_industria_id
        })
        continue

    # si no cae en ninguna categoría, ignoramos la fila

# crear dataframes
df_rubros = pd.DataFrame(rubros)
df_industrias = pd.DataFrame(industrias)
df_actividades = pd.DataFrame(actividades)

# asegurar columnas y tipos
if df_rubros.empty:
    df_rubros = pd.DataFrame(columns=['rubro_id', 'nombre'])
if df_industrias.empty:
    df_industrias = pd.DataFrame(columns=['industria_id', 'nombre', 'rubro_id'])
if df_actividades.empty:
    df_actividades = pd.DataFrame(columns=['actividad_id', 'codigo', 'nombre', 'industria_id'])

# crear carpetas de salida si no existen
csv_dir = 'CSV'
json_dir = 'JSON'
os.makedirs(csv_dir, exist_ok=True)
os.makedirs(json_dir, exist_ok=True)

# escribir CSVs en la carpeta CSV
csv_rubros = os.path.join(csv_dir, 'rubros.csv')
csv_industrias = os.path.join(csv_dir, 'industrias.csv')
csv_actividades = os.path.join(csv_dir, 'actividades.csv')

df_rubros.to_csv(csv_rubros, index=False, encoding='utf-8-sig')
df_industrias.to_csv(csv_industrias, index=False, encoding='utf-8-sig')
df_actividades.to_csv(csv_actividades, index=False, encoding='utf-8-sig')

# convertir cada CSV (ya tenemos los DataFrames) a JSON bonito en carpeta JSON
mappings = [
    (df_rubros, os.path.join(json_dir, 'rubros.json')),
    (df_industrias, os.path.join(json_dir, 'industrias.json')),
    (df_actividades, os.path.join(json_dir, 'actividades.json')),
]

for df_obj, json_path in mappings:
    records = df_obj.to_dict(orient='records')
    with open(json_path, 'w', encoding='utf-8') as fh:
        json.dump(records, fh, ensure_ascii=False, indent=2)

print(f"Extraídos: {len(df_rubros)} rubros, {len(df_industrias)} industrias, {len(df_actividades)} actividades")
print(f"Archivos CSV creados en: {csv_dir}")
print(f"Archivos JSON creados en: {json_dir}")
