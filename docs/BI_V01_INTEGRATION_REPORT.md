# Banking Intelligence V0.1 · Preparación de integración BI-05A

**TESORIQ PRO · 29 de noviembre de 2026.** Rama independiente `tesoriq/bi-integracion-controlada`. El adaptador histórico y la lectura por propietario se verificaron localmente con cierres sintéticos. El laboratorio continúa como una pantalla separada. La conexión de la nueva lectura con la sesión y la navegación de la aplicación corresponde a BI-05B, sujeto a aprobación.

Seguimiento de la aprobación de Angie y de la candidata posterior en el [informe BI-05B](BI_V01_HISTORIAL.md).

## Auditoría de versiones

| Referencia | Último commit verificado en GitHub | Implicación |
| --- | --- | --- |
| Rama registrada para Streamlit Cloud, `tesoriq/estabilizacion-persistencia-contraste` | [`d58383f`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/d58383f8807088f5016aa454d6c485e65d2573a5) | Base del flujo vigente de autenticación, conciliación e historial. Los registros aportados identifican la rama y `aplicacion.py`. El SHA servido en ese proceso sigue sin verificación independiente. |
| UI Premium en revisión, `tesoriq/ui-premium-fase-2` | [`21ed47c`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/21ed47c0c01f9f95ee748f756f0f0dc34f6c795f) | Cambia `aplicacion.py`, `interfaz.py`, tema, logo y pruebas de navegación. Documentación y futuras conexiones de ruta requieren revisión si se incorpora primero UI Premium. |
| Base técnica de BI-05A, `tesoriq/banking-intelligence-lab` | [`88620f5`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/88620f56cb2780793062ca5e477692ec169f2bdf) | Contiene BI-03, las tres modalidades y el laboratorio BI-04. Se derivó de esta base para probar el adaptador sin combinar UI Premium. |
| Diseños y motor | [BI-02 `638fc05`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/638fc05fb72cc27f6e786d6360240327e53140a1) y [BI-03 `27c39c8`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/27c39c822a0c15210aef77dcc46ffb2192e42ab5) | Mantienen BI-001 a BI-014 y el criterio de que el efectivo proviene del banco. |

[La aplicación](../aplicacion.py) guarda movimientos de banco y mayor con `serializar_movimiento`, un resumen y una tabla consolidada editable. [El motor](../conciliar.py) usa IDs internos para operar durante un cierre y exige que sean únicos dentro de cada origen. Los prefijos como `B-00001` se pueden repetir entre cierres. [La persistencia versionada](../migraciones/001_persistencia.sql) guarda el JSON como texto y tiene unicidad por `(usuario_id, id_cierre)`. El selector histórico activo opera sobre índices de presentación. BI-05B debe resolver el identificador del cierre, no usar ese índice como autorización.

## Matriz de compatibilidad

| Campo o fuente histórica | Uso de BI-05A | Límite o incidencia |
| --- | --- | --- |
| `historial.usuario_id` y `historial.id_cierre` | Propietario y cierre provienen de la fila autorizada en la base. | El JSON no concede acceso ni cambia el ID del cierre. |
| `historial.creado_en`, `etiqueta`, `fecha_cierre` y contadores | Fecha de listado y resumen informativo del cierre. | La fecha de cierre no reemplaza una fecha bancaria ausente. Los contadores legados no se suman como movimientos. |
| `movs_banco_raw[].fecha`, `monto`, `moneda`, `origen` | Fecha ISO, importe firmado `Decimal`, VES y origen bancario. Se conserva el registro de origen normalizado de cada fila. | La ausencia, origen incorrecto o valor inválido da una incidencia y excluye esa fila del total. El adaptador no aplica los valores por defecto de la reapertura de Conciliaciones. |
| `movs_banco_raw[].descripcion` y `referencia` | Texto almacenado, incluidos espacios o ceros iniciales si sobreviven en el cierre. | Un campo ausente se señala. El cierre puede haber perdido el formato del archivo fuente antes del guardado. |
| `movs_banco_raw[].id` y posición | ID legado, ordinal del arreglo, procedencia por cierre y lado. | Repetir un ID interno dentro de un origen del mismo cierre produce incidencia para todas sus filas. No se usa como ID bancario, ni para unir distintos cierres. |
| `movs_libros_raw` | Observaciones contables separadas del efectivo. | El cierre vigente carece de rol de línea, asiento y código verificable de contrapartida. Se mantiene como contexto, sin homologación automática. El perfil sintético de BI-04 sí atribuye una línea de banco de manera explícita para M1. |
| `consolidado_rows`, marcas, ajustes, tasas, saldos opcionales y texto de IA | El acceso conserva el payload original. La proyección BI utiliza solamente el resumen permitido y los arreglos de movimientos. | El consolidado, que puede contener importes `float`, etiquetas editables y valores no finitos, queda fuera de la clasificación. Las marcas no permiten recuperar el estado de conciliación de cada fila. |
| Cuenta bancaria, archivo, lote fuente, hoja, fila física, ID nativo, fecha valor y vínculos por línea | Se conserva el ordinal histórico y se exige una asociación explícita de cuenta procedente del servidor. | La app vigente no guarda estos metadatos verificables de procedencia. Si no hay asociación, el cierre queda fuera del análisis. El hash de BI identifica la proyección, mientras el payload original permanece en su almacenamiento de origen. |

## Adaptador y controles de datos

- [`historial_bi.py`](../historial_bi.py) lista identificadores y fechas de cierres propios, consulta un cierre seleccionado y entrega los registros autorizados al piloto de lectura. [`adaptadores/historial.py`](../banking_intelligence/adaptadores/historial.py) proyecta el JSON por lista de campos permitidos. Un JSON ilegible, una raíz distinta de un objeto o claves repetidas se mantienen fuera del análisis. Los valores no finitos de los movimientos quedan señalados e inválidos para su interpretación, sin afectar el historial original.
- Repetir la selección del mismo cierre produce una sola carga. La identidad entre cierres utiliza el criterio conservador de BI-03. Una observación de otro cierre que comparta fecha, moneda e importe con un movimiento existente queda visible en revisión y fuera del total de identidades resueltas. Dos filas legítimas del mismo cierre con importe igual se conservan si tienen IDs internos distintos. Sin un ID bancario confiable todavía puede quedar solapamiento por revisar si también cambian fecha o importe.
- Los cierres sin detalle bancario muestran un resumen y producen cero movimientos de efectivo, aunque tengan datos del mayor o un consolidado. El estado de conciliación del detalle histórico queda como **desconocido** cuando el JSON carece de vínculo verificable. La evaluación de categoría y su estado de confirmación se mantienen separados.
- La salida del laboratorio sigue usando archivos sintéticos versionados. **Importe VES** se entrega a Streamlit como columna numérica con dos decimales. La conversión a número se limita a la tabla de las muestras. El motor, los totales y los importes originales mantienen precisión decimal. Se mejoraron el contraste de los textos secundarios y el tamaño de los recuentos en los estilos propios del laboratorio. [Formato de columnas numéricas de Streamlit](https://docs.streamlit.io/develop/api-reference/data/st.column_config/st.column_config.numbercolumn)

## Seguridad y aislamiento

La capa recibe el contexto ya autenticado del servidor, con un identificador de usuario entero válido. La selección de pantalla solo proporciona el ID del cierre. La consulta parametriza el ID de usuario y el ID de cierre por separado. En la misma sentencia verifica `h.usuario_id` y el estado activo de la cuenta. El rol administrador sigue sujeto a la propiedad del cierre. Una cuenta revocada, un cierre ajeno y una referencia no encontrada devuelven la misma ausencia. La consulta de lista devuelve IDs y fechas del titular, sin payload. [Parámetros vinculados en Psycopg](https://www.psycopg.org/psycopg3/docs/basic/params.html)

Las pruebas ejecutaron las consultas en SQLite en memoria, adaptando solo el marcador de parámetros. Se comprobó que un identificador alterado sigue siendo un valor, que dos dueños con la misma clave solo reciben su propia fila y que el usuario revocado pierde acceso en la siguiente lectura. Un caso activó el modo de solo lectura de SQLite y comparó el payload antes y después. Las llamadas de esta capa fueron `SELECT`.

La garantía comprobada corresponde a estas consultas y al origen confiable del contexto. El esquema versionado carece de políticas de seguridad por fila. Una conexión PostgreSQL con permisos más amplios constituye otra frontera de acceso. En BI-05B deberán comprobarse los permisos efectivos y el recorrido autenticado en un entorno autorizado. La defensa por filas y la autorización por empresa pertenecen al diseño de persistencia posterior. [Seguridad por fila en PostgreSQL](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)

## Pruebas y controles

| Evidencia local | Resultado |
| --- | --- |
| Base BI-04 en su rama | **38 de 38**. |
| Rama BI-05A | **52 de 52**. Incluye los 38 casos de BI-04, 13 pruebas del adaptador y aislamiento, y 1 de importe numérico en la tabla. |
| M1 y M1 con solapamiento T08 | M1 muestra 4 movimientos y **785,00 VES**. T08 separa 1.000,00 VES en duda y conserva el total. |
| M2 y M3 | Ambos muestran 12 movimientos y **278,00 VES**. M2 contiene 1 revisión de clasificación por contradicción. M3 contiene 3 movimientos sin clasificar y 0 en revisión. |
| Nuevo adaptador histórico | Cierre completo sintético con 4 movimientos, entradas de 1.000,00 VES, salidas de −215,00 VES y control de **785,00 VES**. Los originales permanecieron idénticos. Un cierre sin banco produjo 0 movimientos. Dos cierres solapados separaron una observación de 1.000,00 VES del control de **797,00 VES**. |
| Laboratorio en Chromium 158 | En escritorio a 1440×1150 se recorrieron M1, M2, M3, T08, la búsqueda y la evidencia contradictoria. El orden ascendente por importe mostró primero `BN-004` (−500,00 VES) en M2. El contraste del texto secundario sobre el panel fue de **10,52:1**. La pantalla inicial en 390×844 quedó dentro del ancho disponible. |

Reproducción desde la raíz de la rama, con Python 3.12 y Streamlit 1.67.0.

```powershell
python -m pip install -r requirements.txt "streamlit==1.67.0"
python -m unittest discover -s tests -v
python -m streamlit run laboratorio_bi.py --server.address=127.0.0.1 --browser.gatherUsageStats=false
```

| Requisito | Estado vigente |
| --- | --- |
| EST-01 · Persistencia | **Pendiente en nube.** No hay evidencia de un reinicio y de la reapertura del mismo cierre por las dos cuentas sintéticas. |
| EST-02 · Aislamiento | **Verificado localmente para el adaptador. Pendiente en nube.** Falta ejecutar en un entorno autorizado con sesión, cuentas, permisos y revocación reales de prueba. |
| EST-03 · Regresión visual y funcional | **Parcial en nube.** Se observó acceso y consulta de un cierre en la app indicada. Los indicadores locales M2 coinciden con lo que Angie observó. Faltan la aceptación visual completa y el recorrido sintético con importación, guardado, reapertura y exportación en nube. |
| EST-04 · Restauración | **Parcial.** Hay referencia de código y punto de retorno previo. La copia de datos, las versiones efectivas desplegadas y la prueba de restauración correspondiente todavía requieren evidencia. |

## Integración, actualización y restauración futuras

1. **Con aprobación de BI-05B**, volver a comprobar la punta de la rama activa y el estado de UI Premium. Crear una rama candidata desde la versión que entonces esté desplegada y trasladar las piezas aprobadas de BI-05A. Revisar primero los cambios concurrentes que afecten `aplicacion.py`, `interfaz.py` y pruebas de navegación.
2. Reutilizar la entrada **Inteligencia bancaria** existente. Mantenerla en «Próximamente» salvo en el recorrido autorizado y usar una vista de consulta explícita de cierres del usuario activo. La futura vista recibe el contexto de sesión del servidor, lista los cierres permitidos y revalida el cierre por ID en cada lectura. Validar también la asociación de cuenta antes del análisis. Evitar compartir en caché payloads o resultados entre cuentas.
3. En local, verificar consentimiento de alcance, las tres modalidades y el recorrido de propietario, segunda cuenta, administrador y revocación. Ejecutar las regresiones y registrar la referencia candidata. La validación de Supabase y los requisitos de nube se realizan por separado con datos sintéticos y autorización antes de habilitar la ruta en el entorno activo.
4. Si se autoriza actualizar la aplicación existente, registrar su SHA, verificar el punto de restauración de código y documentar el estado de la copia de datos que corresponda a EST-04. Aplicar el cambio únicamente en la misma rama configurada por Streamlit y verificar desde su URL habitual que el acceso, la conciliación y la lectura están disponibles.
5. Para recuperar la versión anterior, solicitar autorización de reversión. Restablecer la interfaz y el código mediante un commit de reversión en la misma rama. Si hubo cambios posteriores, revisar una reversión que conserve los cambios compatibles. Volver a comprobar acceso e historial en el mismo enlace. La reversión de esta integración de lectura opera sobre el código. Cualquier restauración de datos exige su propio diagnóstico y autorización.

BI-05A deja la navegación productiva fuera del adaptador. **BI-05B requiere aprobación antes de implementar o activar la ruta.**
