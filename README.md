# Status de despacho

Herramientas para clasificar el reporte Zeus por **STATUS_DESPACHO** (desde `Estado`) y **TIPO_FLOTA** (desde `Flota`), y seguir el avance del despacho por placa y vuelta.

## `index.html` — dashboard web
Publicado en https://status-despacho.vercel.app. También se puede abrir el archivo directamente en el navegador. La página no trae datos incorporados: abre vacía hasta que se carga un archivo.
- Tabla dinámica y barras de avance por **negocio y vuelta** (por defecto), placa y vuelta, negocio y placa, negocio, tipo de flota, flota, placa, vuelta, turno, estado TMS o motivo de inventario.
- Filtros por Turno, Placa, Vuelta, Flota, Negocio y Estado TMS.
- **Cruce con TMS**: carga junto al Zeus uno o varios reportes TMS (`reportebyTMS…xlsx`), en cualquier orden; la página reconoce cada archivo. Se cruza `Codigo Seguimiento` (Zeus) = `RASTREO` (TMS). Si un rastreo aparece en varios archivos se usa el de `FECHA_ESTADO` más reciente.
- **Turno por flota**: cada flota tiene un turno fijo (ver tabla de reglas). Las flotas sin turno aparecen como «Sin turno asignado» y la página avisa cuáles son.
- **Negocio de origen por placa**: el botón «Asignar negocio» abre la lista de placas del reporte para asignar a cada una FALABELLA-VES, BTL LURIN o TOTTUS HUACHIPA (una por una o varias marcadas a la vez). Las asignaciones valen solo por el día: a la medianoche (hora de Lima) todas las placas quedan sin negocio, aunque la página esté abierta. «Desasignar todas» las borra antes; para quitar solo algunas, márcalas y aplica «Sin negocio asignado». La asignación se comparte con todos. «Negocio» aparece como filtro y en «Filas de la tabla», solo o junto con la placa («Negocio y placa»). La lista de negocios se edita en `NEGOCIOS` dentro de `index.html`.
- **Inventariado**: pega códigos de seguimiento y un motivo para marcarlos como inventariados. La lista se comparte con todos; también se puede exportar e importar como CSV para pasarla a otro equipo.
- Clic en una celda para ver sus códigos de seguimiento; botones para copiar la tabla o los códigos a Excel.
- Sugiere agrupar placas con posibles errores de tipeo (O/0, I/1, S/5…); solo agrupa si el usuario acepta.
- **Datos compartidos en tiempo real**: el archivo se procesa en el navegador y el resultado (Zeus, TMS, negocios por placa del día, inventariado y placas agrupadas) se guarda en Supabase. Todos los que tienen la web abierta ven al instante lo que otro usuario cargó o asignó; quien entra después ve lo último cargado. Bajo el botón «Cargar archivos» un punto verde indica «En vivo». Cualquiera con el enlace de la web puede ver y cambiar estos datos.

### Configurar Supabase
Proyecto: `status-despacho` (plan gratis, región São Paulo). En plan gratis Supabase pausa el proyecto tras una semana sin uso; se reactiva desde el panel de Supabase.
1. Ejecuta `supabase/tablero.sql` una vez en el SQL Editor del proyecto (crea la tabla `tablero`, sus permisos y la función `parchar`).
2. Copia la URL del proyecto y la clave publicable (anon) en `SB_URL` y `SB_KEY` dentro de `index.html`. Con esos valores vacíos la página funciona como antes, solo en el navegador.

Las reglas se editan al inicio del `<script>` de `index.html`: `SM` (status), `FM` (tipo de flota), `TURNO_FLOTA` (turno), `NEGOCIOS` (negocios de origen) y `TMS_RULES` (cruce con TMS).

## `agregar_status_despacho.py` — Google Colab
Pega el script en una celda de Colab y ejecútalo: pide subir el reporte y descarga `<nombre>_STATUS.xlsx` con las columnas STATUS_DESPACHO y TIPO_FLOTA. Usa las mismas reglas de Zeus que el dashboard, pero no hace el cruce con TMS ni el inventariado.

## Reglas
### Status (`Estado` de Zeus)
| Estado | STATUS_DESPACHO |
|---|---|
| ASIGNADO A FLOTA | Recepción |
| ETIQUETADO | Etiquetado |
| ANCLADO | Anclaje |
| CONSOLIDADO A CONTAINER, TRASPASADO A DROPZONE, CUARENTENA | En proceso dropzone |
| ADICIONAL, APROBADO | Listo para despacho |
| RECHAZADO | En gestión de devolución |
| DESPACHADO | Despachado |
| RETIRADO | Retirado de despacho |

Valores nuevos quedan como `SIN CLASIFICAR`.

### Tipo de flota y turno
| Flota | TIPO_FLOTA / Turno |
|---|---|
| OF MOTORIZADOS, VANS RUTEO DINAMICO, VANS RUTEO ESTATICO, MBOX SODIMAC, MBOX SENDER | T1 |
| OLVA, ANDES, CTT NORTE CHICO | T3 |
| SIN FLOTA | S/T |

### Cruce con TMS (`ESTADO_TMS`)
| Estado TMS | Status final |
|---|---|
| Cuarentena | Gestión post venta |
| En bodega Crossdock | Se respeta el status de Zeus |
| En Reparto, Entregado, Excepción de Entrega | Despachado |
| Rechazado | En gestión de devolución |
| Otros estados | Se respeta el status de Zeus (marcado «revisar») |
| Rastreo no encontrado en TMS | Se respeta el status de Zeus |

Si el estado de Zeus es **CUARENTENA**, se respeta Zeus (En proceso dropzone) sin importar el estado TMS (`ZEUS_GANA` en `index.html`).

### Inventariado
Un código marcado como inventariado pasa a **Inventariado**, por encima del status de Zeus y de TMS, salvo que esté en Cuarentena en TMS: en ese caso se mantiene como Gestión post venta.
