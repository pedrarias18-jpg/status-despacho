# ============================================================
#  Agregar columnas STATUS_DESPACHO y TIPO_FLOTA a reporte Zeus (Google Colab)
#  Uso: Entorno de ejecución > Ejecutar todo. Sube el .xlsx cuando
#  lo pida y se descargará el archivo con la columna nueva.
# ============================================================
import unicodedata
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from copy import copy

# --- Reglas de agrupación (edita aquí si cambian) ---
MAPEO = {
    "ADICIONAL":        "Listo para despacho",
    "APROBADO":         "Listo para despacho",
    "ASIGNADO A FLOTA": "Recepción",
    "ETIQUETADO":       "Etiquetado",
    "ANCLADO":          "Anclaje",
    "CONSOLIDADO A CONTAINER": "En proceso dropzone",
    "TRASPASADO A DROPZONE":   "En proceso dropzone",
    "CUARENTENA":              "En proceso dropzone",
    "DESPACHADO":       "Despachado",
    "RECHAZADO":        "En gestión de devolución",
    "RETIRADO":         "Retirado de despacho",
}
MAPEO_FLOTA = {
    "OF MOTORIZADOS":      "T1",
    "VANS RUTEO DINAMICO": "T1",
    "VANS RUTEO ESTATICO": "T1",
    "OLVA":                "T3",
    "ANDES":               "T3",
    "CTT NORTE CHICO":     "T3",
    "MBOX SODIMAC":        "T1",
    "MBOX SENDER":         "T1",
    "SIN FLOTA":           "S/T",
}
SIN_MAPEO = "SIN CLASIFICAR"   # valor si aparece un Estado/Flota nuevo

# (columna origen, columna nueva, reglas)
COLUMNAS = [
    ("Estado", "STATUS_DESPACHO", MAPEO),
    ("Flota",  "TIPO_FLOTA",      MAPEO_FLOTA),
]


def normalizar(txt):
    """Mayúsculas, sin espacios extra ni tildes, para que 'Aprobado ' = 'APROBADO'."""
    if txt is None:
        return ""
    txt = " ".join(str(txt).split()).upper()
    return "".join(c for c in unicodedata.normalize("NFD", txt)
                   if unicodedata.category(c) != "Mn")


def agregar_columna(ws, col_origen, col_nueva, reglas):
    reglas_norm = {normalizar(k): v for k, v in reglas.items()}
    encabezados = [c.value for c in ws[1]]
    if col_origen not in encabezados:
        raise ValueError(f"No se encontró la columna '{col_origen}'")
    idx_origen = encabezados.index(col_origen) + 1

    # Si la columna ya existe (archivo procesado antes), se sobrescribe
    if col_nueva in encabezados:
        idx_nueva = encabezados.index(col_nueva) + 1
    else:
        idx_nueva = ws.max_column + 1
        celda_h = ws.cell(row=1, column=idx_nueva, value=col_nueva)
        ref = ws.cell(row=1, column=idx_nueva - 1)   # copia estilo del encabezado
        if ref.has_style:
            celda_h.font, celda_h.fill = copy(ref.font), copy(ref.fill)
            celda_h.border, celda_h.alignment = copy(ref.border), copy(ref.alignment)
        ws.column_dimensions[get_column_letter(idx_nueva)].width = 26

    for fila in range(2, ws.max_row + 1):
        valor = ws.cell(row=fila, column=idx_origen).value
        if valor is None or str(valor).strip() == "":
            nuevo = ""
        else:
            nuevo = reglas_norm.get(normalizar(valor), SIN_MAPEO)
        ws.cell(row=fila, column=idx_nueva, value=nuevo)


def procesar(ruta_entrada, ruta_salida):
    # openpyxl conserva el formato original del archivo
    wb = load_workbook(ruta_entrada)
    ws = wb.active
    for col_origen, col_nueva, reglas in COLUMNAS:
        agregar_columna(ws, col_origen, col_nueva, reglas)
    wb.save(ruta_salida)

    # Resumen de control (equivalente a la tabla dinámica)
    df = pd.read_excel(ruta_salida)
    print(pd.crosstab(df["TIPO_FLOTA"], df["STATUS_DESPACHO"],
                      margins=True, margins_name="Total general").to_string(), "\n")
    for col_origen, col_nueva, _ in COLUMNAS:
        nuevos = df.loc[df[col_nueva] == SIN_MAPEO, col_origen].unique()
        if len(nuevos):
            print(f"⚠️  Valores de '{col_origen}' sin regla (agrégalos al mapeo): {list(nuevos)}")
    print(f"✅ Archivo generado: {ruta_salida}")


if __name__ == "__main__":
    try:                                   # --- Google Colab ---
        from google.colab import files
        subidos = files.upload()
        for nombre in subidos:
            salida = nombre.rsplit(".", 1)[0] + "_STATUS.xlsx"
            procesar(nombre, salida)
            files.download(salida)
    except ImportError:                    # --- Uso local: python script.py archivo.xlsx ---
        import sys
        for nombre in sys.argv[1:]:
            procesar(nombre, nombre.rsplit(".", 1)[0] + "_STATUS.xlsx")
