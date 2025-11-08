# Extracción de rubros, industrias y actividades desde `codigos_sii.csv`

Resumen

Este proyecto contiene un script (`scrapping.py`) que procesa un CSV descargado del SII (`codigos_sii.csv`) y extrae tres entidades relacionales pensadas para poblar una base de datos:

- Rubros (categorías amplias)
- Industrias (subcategorías dentro de un rubro)
- Actividades (codificadas, pertenecen a una industria)

Plan de extracción implementado

1. Detecta rubros: filas donde todas las celdas no vacías son idénticas (captura cabeceras tipo colspan).
2. Detecta industrias: filas cuyo primer campo es la palabra "Código" y el segundo campo contiene el nombre de la industria.
3. Detecta actividades: filas cuyo primer campo es un código numérico (ej. `011101`).
4. Normaliza espacios y saltos de línea.
5. Asigna ids secuenciales y mantiene integridad referencial entre tablas.
6. Guarda resultados en CSV y en JSON.

Requisitos

- Python 3.8+
- pandas

Instalación (recomendada en un virtualenv)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Uso

Ejecuta el script desde la raíz del proyecto (donde está `codigos_sii.csv`):

```bash
python3 scrapping.py
```

Salida

Al ejecutarlo se generan dos carpetas nuevas (si no existen):

- `CSV/` — contiene los CSV generados:
  - `CSV/rubros.csv` — columnas: `rubro_id`, `nombre`
  - `CSV/industrias.csv` — columnas: `industria_id`, `nombre`, `rubro_id`
  - `CSV/actividades.csv` — columnas: `actividad_id`, `codigo`, `nombre`, `industria_id`

- `JSON/` — contiene los mismos datos en formato JSON (arrays de objetos):
  - `JSON/rubros.json`
  - `JSON/industrias.json`
  - `JSON/actividades.json`

Estructura y relaciones

- `industrias.rubro_id` referencia `rubros.rubro_id`.
- `actividades.industria_id` referencia `industrias.industria_id`.
- Los ids son enteros secuenciales iniciando en 1, pensados para insertar directamente en tablas relacionales.

Manejo de casos especiales

- Si el CSV presenta actividades sin una industria previa, el script crea una industria genérica llamada `Sin industria` bajo un rubro genérico `Sin rubro` (si es necesario) para evitar referencias huérfanas.
- Se normalizan los espacios y saltos de línea, pero no se aplica una normalización semántica avanzada (acentos, mayúsculas) por defecto.

Control de versiones

- Se añadió un archivo `.gitignore` que excluye las carpetas `CSV/` y `JSON/` y otros archivos temporales y del entorno virtual.

Ver resultados rápidos

```bash
# listar archivos generados
ls -la CSV JSON

# ver las primeras líneas
head -n 10 CSV/rubros.csv
head -n 10 CSV/industrias.csv
head -n 10 CSV/actividades.csv
```

Siguientes pasos recomendados

- Validar manualmente muestras para confirmar asignaciones rubro→industria→actividad.
- (Opcional) Normalizar nombres (eliminar tildes, casefold) para evitar duplicados semánticos antes de generar ids.
- (Opcional) Generar scripts SQL o usar SQLAlchemy para insertar los CSV directamente en la base de datos destino (p. ej. Postgres o SQLite).
- Añadir tests unitarios que validen la heurística de detección sobre ejemplos de filas edge-case.

Contacto

Si quieres que añada: soporte para argumentos CLI (ruta de entrada / salida), generación de SQL o carga directa a una base de datos, dímelo y lo implemento.
