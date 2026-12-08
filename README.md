# Status de despacho

Herramientas para clasificar el reporte Zeus por **STATUS_DESPACHO** (desde `Estado`) y **TIPO_FLOTA** (desde `Flota`).

## `index.html` — dashboard web
Abre el archivo en el navegador (o publícalo con GitHub Pages) y carga el `.xlsx` de Zeus. La página no trae datos incorporados: abre vacía hasta que se carga un archivo.
- Tabla dinámica por tipo de flota, flota, placa o vuelta, con filtros por Placa, Vuelta y Flota.
- Clic en una celda para ver sus códigos de seguimiento.
- Sugiere agrupar placas con posibles errores de tipeo (O/0, I/1, S/5…); solo agrupa si el usuario acepta.
- El archivo se procesa en el navegador; no se sube a ningún servidor.

## `agregar_status_despacho.py` — Google Colab
Pega el script en una celda de Colab y ejecútalo: pide subir el reporte y descarga `<nombre>_STATUS.xlsx` con las dos columnas nuevas.

## Reglas
| Estado | STATUS_DESPACHO |
|---|---|
| ADICIONAL, APROBADO | Listo para despacho |
| ASIGNADO A FLOTA | Pendiente |
| DESPACHADO | Despachado |
| ETIQUETADO | En proceso |
| RECHAZADO | En gestión de devolución |
| RETIRADO | Retirado de despacho |

| Flota | TIPO_FLOTA |
|---|---|
| OF MOTORIZADOS, VANS RUTEO DINAMICO, VANS RUTEO ESTATICO | T1 |
| OLVA, ANDES, CTT NORTE CHICO | T3 |
| SIN FLOTA | S/T |

Valores nuevos quedan como `SIN CLASIFICAR`.
