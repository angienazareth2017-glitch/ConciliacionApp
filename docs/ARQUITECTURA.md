# Arquitectura y persistencia actuales

La línea base de este diagnóstico es el commit `dad62ec` de `tesoriq/estabilizacion-persistencia-contraste`. `main` se encontraba en `da354ae` y usa SQLite. El esquema descrito corresponde a la rama con PostgreSQL.

## Componentes y archivos

| Archivo o carpeta | Función |
| --- | --- |
| `aplicacion.py` | Entrada de Streamlit. Contiene acceso, navegación, importación, consolidado, gestión de usuarios, historial, exportaciones y el asistente opcional. |
| `seguridad.py` | Autenticación y persistencia de usuarios y cierres mediante Psycopg. |
| `conciliar.py` | Núcleo Python. Normaliza y valida movimientos, ejecuta C1–C4, trata reversos y anulaciones y calcula el cuadre. |
| `tasas.py` | Tabla de tasas en memoria, carga y conversiones por fecha con precisión decimal. |
| `preparar_bd.py` y `migraciones/001_persistencia.sql` | Inicialización privada del esquema y alta inicial, o importación desde una copia SQLite. |
| `requirements.txt` | Rangos de dependencias de ejecución. |
| `.streamlit/config.toml` y `supabase-ca.crt` | Tema y certificado público para la verificación TLS, respectivamente. |
| `.gitignore` y `.devcontainer/devcontainer.json` | Exclusión de archivos locales y configuración de desarrollo. |
| `README_IMPLEMENTACION.txt` | Guía de preparación, permisos y despliegue de prueba. |
| `Aceeso.py`, `Imagen diseño.py`, `benchmark_tesoriq.py` | Entrada alternativa que importa la app, archivo vacío y banco sintético independiente, respectivamente. |

Es una aplicación Python de un solo servicio web. Streamlit maneja UI y sesión, Pandas prepara datos tabulares, openpyxl lee y exporta XLSX, xlrd soporta XLS, python-docx genera Word, Psycopg conecta con PostgreSQL y el SDK de OpenAI se usa para consultas opcionales a un proveedor compatible. El contenedor de desarrollo declara Python 3.11. El repositorio usa rangos, no un archivo de bloqueo. El despliegue de prueba reportado es Streamlit Cloud con Supabase como PostgreSQL externo.

```mermaid
flowchart TD
    A["Archivos banco y SAP"] --> B["Importación en Streamlit"]
    B --> C["Movimientos en sesión"]
    C --> D["Motor C1–C4"]
    D --> E["Consolidado y exportación"]
    E -->|Guardar en Historial| F["Cierre en PostgreSQL"]
    F --> G["Consulta y edición"]
    F -->|Reapertura| D
```

## Esquema versionado de PostgreSQL

El esquema `tesoriq` contiene dos tablas. Esta estructura se leyó del SQL versionado. La inspección del catálogo de Supabase y de sus permisos efectivos queda pendiente.

| Tabla | Campos y controles |
| --- | --- |
| `tesoriq.usuarios` | `id` bigint de identidad y clave primaria. `username` texto obligatorio y único con comparación insensible a mayúsculas ASCII. `nombre`, `password_hash` y `salt` texto obligatorio. `rol` texto restringido a `admin` o `usuario`. `activo` booleano obligatorio, predeterminado verdadero. `creado_en` timestamp sin zona, con valor predeterminado en UTC. |
| `tesoriq.historial` | `id` bigint de identidad y clave primaria. `usuario_id` bigint obligatorio y clave foránea a `usuarios.id`, con eliminación en cascada. `id_cierre` texto obligatorio. `payload` texto obligatorio que contiene JSON. `creado_en` timestamp sin zona, con valor predeterminado en UTC. Unicidad por `(usuario_id, id_cierre)` e índice por usuario, fecha e identificador para la consulta del historial. |

La relación es de un usuario a muchos cierres. El esquema revoca permisos públicos. La guía concede al rol de servicio lectura e inserción en usuarios, actualización de `activo` y lectura, inserción y eliminación de cierres con actualización del `payload`. Esa conexión de servicio es compartida. El aislamiento por cuenta depende de que la aplicación use el identificador de su sesión al consultar o modificar cierres. Las operaciones de historial especifican ese filtro. No se encontraron políticas PostgreSQL de seguridad por fila, entidades de empresa, membresías, cuentas bancarias persistentes ni bitácora de operaciones.

Las contraseñas de TESORIQ usan PBKDF2-HMAC-SHA256 con 310.000 iteraciones y sal aleatoria por usuario. La sesión conserva la identidad y el rol, consulta de nuevo la cuenta y su estado en cada ejecución y se cierra manualmente o al detectar 30 minutos de inactividad en una interacción posterior. El perfil `admin` puede listar, crear y activar o desactivar cuentas. No tiene una pantalla para abrir el historial de otra persona. La conexión de servicio y las cuentas con privilegios de base de datos tienen un alcance distinto al rol funcional de administrador.

## Qué información persiste

| Información | Ubicación y límite |
| --- | --- |
| Usuario, perfil, estado y contraseña protegida | Filas en PostgreSQL. |
| Movimientos activos y resultado antes de guardar | `st.session_state`. Cerrar la sesión o perder su conexión puede descartar el trabajo sin guardar. |
| Adjuntos de origen | Se leen desde los archivos cargados. El esquema no almacena los archivos binarios ni un catálogo de importaciones. |
| Movimientos de un cierre guardado | `movs_banco_raw` y `movs_libros_raw` dentro de `payload`. Cada movimiento retiene `id`, `origen`, `fecha`, `monto` serializado como texto, `descripcion`, `referencia` y `moneda`. Son movimientos normalizados. Las columnas de la fila fuente que contenía `Movimiento.datos` quedan fuera. |
| Resultado guardado | Etiqueta, fecha del cierre, tolerancia C2, contadores, filas del consolidado, verificación opcional de saldos iniciales y texto del asistente cuando existe. El consolidado guarda las columnas exportables, incluidas naturaleza, observaciones y datos de conversión si se calcularon. |
| Tasas, cuentas de banco, reglas y etiquetas de la interfaz | En memoria de la sesión. Las tasas que aparecen en el consolidado guardado forman parte de esa instantánea. |
| Período y cuenta elegidos durante la importación | La vista permite elegirlos. El cierre actual carece de una relación durable con una cuenta y con un lote de importación. Las fechas consultables se pueden reconstruir a partir de los movimientos guardados cuando están completos. |

Cada guardado nuevo genera un identificador de cierre. La edición del historial actualiza el registro de ese usuario. Reabrir reconstruye los movimientos disponibles y vuelve a ejecutar el motor con la tolerancia C2 guardada. La reapertura no reconstruye necesariamente anulaciones que dependían de columnas descartadas, aprobaciones manuales ni ajustes del consolidado. El consolidado guardado se conserva como la vista histórica del cierre, mientras exista el registro.

La herramienta de migración puede leer una copia SQLite con un administrador activo y trasladar los datos a un destino vacío. Conserva identificadores y relaciones y ajusta las secuencias. El uso de esta ruta con datos anteriores del cliente no está acreditado. El historial JSON más antiguo requiere identificar de forma expresa a su propietario.
