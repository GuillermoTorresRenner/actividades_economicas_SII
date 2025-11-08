Extracción de rubros, industrias y actividades desde `codigos_sii.csv`

Qué hace

- Lee `codigos_sii.csv` que contiene la tabla descargada del SII.
- Detecta: 1) rubros (filas donde todas las celdas no vacías son iguales), 2) industrias (filas con primera celda "Código" y segunda columna con el nombre), y 3) actividades (filas cuyo primer valor es un código numérico).
- Genera tres CSVs con ids y referencias: `rubros_extr.csv`, `industrias_extr.csv`, `actividades_extr.csv`.

Requisitos

- Python 3.8+ y pandas

Instalación (recomendado en un virtualenv)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Uso

```bash
python3 scrapping.py
```

Salida

- rubros_extr.csv: columnas [rubro_id, nombre]
- industrias_extr.csv: columnas [industria_id, nombre, rubro_id]
- actividades_extr.csv: columnas [actividad_id, codigo, nombre, industria_id]

Notas y supuestos

- Si hay filas "huérfanas" (actividad sin industria previa) se crean entradas genéricas "Sin rubro" o "Sin industria" para mantener referential integrity.
- Se normalizan espacios y saltos de línea.
- Si la estructura del CSV cambia (p. ej. diferente orden de columnas), puede requerirse ajustar el script.

Siguientes pasos recomendados

- Validar manualmente algunas muestras para comprobar asignaciones.
- Cargar los CSVs en la base de datos usando las ids generadas.
- Mejorar normalización (acentos, mayúsculas) según la necesidad.

