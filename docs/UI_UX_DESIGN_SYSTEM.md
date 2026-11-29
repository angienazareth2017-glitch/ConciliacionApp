# Sistema visual de TESORIQ PRO

Primera entrega en la rama `tesoriq/rediseno-ui`, a partir de `1ccc577` de `tesoriq/banking-intelligence-documentacion`. Esa base incluye el cierre técnico de estabilización en `230fcad`, el acceso por cuenta y el historial en PostgreSQL.

## Diagnóstico inicial

| Área | Punto de partida | Cambio de la primera entrega |
| --- | --- | --- |
| Acceso | Banner claro y formulario de ancho completo. La marca aparecía principalmente dentro de la sesión. | Portada de marca y formulario con jerarquía propia, dispuestos en columnas en escritorio y apilados en móvil. |
| Navegación | Un selector principal y dos selectores separados por tipo de función. | Menú lateral con iconos, destino activo, subsecciones operativas y módulos futuros identificados. |
| Inicio | Indicadores de la sesión con ceros por defecto y una lista reciente mezclada con accesos. | Resumen con fuentes declaradas, partidas por origen, acciones rápidas y últimos cierres. |
| Tema | Tema claro y CSS incluido dentro de `aplicacion.py`. | Tema oscuro nativo de Streamlit y estilos reutilizables en un archivo dedicado. Formularios, tablas y alertas conservan sus componentes nativos. |
| Marca | El trébol estaba embebido como SVG dentro de la aplicación. | El mismo vector se extrae a `assets/tesoriq-logo.svg` y se usa en acceso y navegación. La rama de origen carecía de un archivo gráfico independiente. |

## Identidad y componentes

**TESORIQ** es la marca y **TESORIQ PRO** la edición comercial. El eslogan es «Tus finanzas. Más inteligentes.» y el posicionamiento, **Financial Intelligence Platform**.

| Uso | Color |
| --- | --- |
| Menú lateral y fondos de marca | Verde bosque `#10251D` |
| Acción principal y selección activa | Verde esmeralda `#238458` con texto blanco |
| Indicadores, enlaces y foco | Verde menta `#8CE0B5` |
| Fondo principal | Carbón `#171A18` |
| Texto principal | Blanco suave `#F4F6F4` |
| Tarjetas y campos | Superficie `#222A25` |
| Texto de apoyo | `#BACAC0` en componentes propios |
| Separación de tarjetas | `#3F5248` |
| Bordes de controles nativos | `#5A7064` |

Manrope se usa para títulos e indicadores destacados. Inter se usa en la interfaz y los datos. Las fuentes variables de alfabeto latino se sirven desde `static/fonts` y tienen sus licencias OFL en el repositorio. Los iconos Material de los controles nativos mantienen un vocabulario visual común. Los tamaños, espaciado, bordes y estilos de componentes propios viven en `assets/tesoriq.css`. El tema para los controles nativos vive en `.streamlit/config.toml`.

- Mantener etiquetas visibles, foco de teclado y texto de estado en formularios, avisos y botones.
- Reservar el esmeralda para acciones principales o destinos activos. Usar menta para enlaces y énfasis sobre superficies oscuras.
- Identificar las vistas futuras con **Próximamente** en la navegación y en la vista. Esas vistas muestran su estado y carecen de controles de operación.
- En cifras de Inicio, indicar el alcance y la fuente. Usar «—» cuando el dato aún no exista. Usar 0 cuando el recuento conocido sea cero.

## Navegación

| Destino | Vista disponible en la primera entrega |
| --- | --- |
| Inicio | Resumen financiero y accesos a conciliaciones. |
| Conciliaciones | Importar, ejecutar conciliación, consultar reglas y revisar partidas pendientes. |
| Inteligencia bancaria | Próximamente. Alcance aprobado en [BANKING_INTELLIGENCE.md](BANKING_INTELLIGENCE.md). |
| Flujo de efectivo | Próximamente. |
| Tesorería | Próximamente. |
| Gastos bancarios | Próximamente como módulo. Las clasificaciones existentes siguen disponibles en el consolidado. |
| Proyecciones | Próximamente. |
| Reportes | Historial, consolidados, reapertura y exportación existentes. |
| Auditoría | Próximamente. |
| Configuración | Bancos y Cuentas, Tasas BCV, el destino previsto Estados de cuenta y Usuarios para el perfil administrador. |
| Cerrar sesión | Acción de salida de la sesión actual. |

La interfaz contempla tres alcances funcionales aprobados: **usuarios independientes, empresas y grupos empresariales**. El alcance disponible es **Cuenta individual**. La barra lateral muestra «Empresas y grupos · Próximamente». Un selector funcional de empresa o grupo requerirá membresías, autorizaciones y aislamiento de datos. La navegación actual conserva la comprobación del perfil administrador en Usuarios.

## Datos del resumen financiero

`Cierres guardados` cuenta solo el historial de la cuenta autenticada. `Pares conciliados`, `Partidas pendientes` y `Asientos anulados` proceden de la conciliación activa o, si no hay una activa, del último cierre guardado. El desglose compara los pendientes de banco y de mayor del mismo resultado. El listado muestra hasta cinco cierres con acciones para retomar, editar o abrir el consolidado. Cuando faltan datos, la app muestra un estado vacío. El tema no introduce cifras de flujo, porcentajes automáticos, saldos ni series simuladas.

## Verificación de la entrega

Las capturas de acceso e inicio se tomaron en Chromium con los mismos usuarios y movimientos sintéticos en las dos versiones. En la versión nueva se comprobaron el logo, la carga de Inter y Manrope, la navegación, el formulario, la tabla de Usuarios y el aviso para una cuenta sin cierres. El acceso a 390 px no presentó desplazamiento horizontal.

| Elemento comprobado | Contraste de texto |
| --- | --- |
| Campos del formulario y selectores | 13,56:1 |
| Botón de ingreso y destino activo | 4,65:1 |
| Mensaje de error de acceso | 6,38:1 |
| Aviso de historial vacío | 7,02:1 |
| Texto de las filas de la tabla | 16,15:1 |

Se comprobó el foco visible del menú con teclado, el botón secundario al pasar el puntero, el menú desplegable de un selector y la lectura visual de encabezados de la tabla. Las mediciones corresponden a esos componentes en el tema oscuro. [Criterio de contraste WCAG](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum)

La regresión local se ejecutó en Python 3.12 y Streamlit 1.67.0 con `python -m unittest discover -s tests -v`. Pasaron cinco pruebas. Cubren acceso y salida, permisos y desactivación, aislamiento, importación CSV y XLSX, conciliación, guardado, reapertura, exportación y navegación. Se probaron además C1–C4 por separado con datos sintéticos. El entorno de pruebas usó un almacén en memoria. Se verificó que las funciones financieras y de persistencia conservan su código, y que el esquema no se modificó.

## Entrega 2A · Base y diagnóstico

Rama de revisión `tesoriq/ui-premium-fase-2` a partir de `d58383f8807088f5016aa454d6c485e65d2573a5`, commit verificado de `tesoriq/estabilizacion-persistencia-contraste` antes del trabajo. La app actual de Streamlit Cloud sigue siendo el único entorno desplegado.

| Pantalla observada | Diagnóstico | Decisión de 2A |
| --- | --- | --- |
| Acceso | El formulario se veía pequeño como segundo elemento. El trébol antiguo dominaba la portada. | Dos columnas equilibradas, formulario nativo con etiquetas más legibles, logotipo oficial, fondo con degradado sutil y pie de marca. |
| Menú y encabezado | Iconos y texto pequeños. Cada destino futuro tenía su propia etiqueta. Perfil y salida se confundían con el resto de los enlaces. | Agrupar destinos operativos y futuros, ampliar los controles, mostrar un destino activo y dar un área propia al perfil y a Cerrar sesión. |
| Inicio | Los bordes competían con los datos y todas las cifras usaban el mismo color. Las acciones de los cierres tenían escasa separación. | Usar superficies diferenciadas, cifras grandes y tonos con etiquetas. Dar una fila a cada cierre y conservar sus acciones. |
| Importación y Conciliación | Formularios largos con divisiones y emojis, y acciones de ejecución, exportación y asistente con poca separación. | El asistente de carga, los resultados y la organización de acciones quedan en 2B. |
| Historial y Usuarios | Tablas y textos densos. Las acciones principales y destructivas comparten el mismo bloque. | La revisión específica de tablas, estados, perfiles y acciones queda en 2C. |

Se usaron las capturas de la app como referencia visual. Las evidencias comparativas usan cuentas y cierres ficticios.

### Marca, componentes y accesibilidad

- El SVG de la primera fase representa un trébol distinto al del archivo aprobado «Logo moderno TESORIQ con trébol verde.png». La rama incorpora una versión web del archivo aprobado en `static/tesoriq-logo-oficial.jpg`, con la misma composición y una resolución adecuada al tamaño en pantalla. El CSS encuadra el logotipo en una superficie clara para conservar su contraste y sitúa la edición **PRO** junto a él.
- Se conservan verde bosque, esmeralda, menta, carbón y blanco suave. Las superficies propias, el verde de botón, el borde de controles, los colores de estados y el foco viven en `assets/tesoriq.css`. El esquema nativo y la carga local de Manrope e Inter siguen en `.streamlit/config.toml`. Los iconos de los nuevos componentes usan Material Symbols Rounded, la misma familia que los controles de Streamlit.
- Las acciones primarias tienen relleno, las secundarias borde y las de navegación sin seleccionar se muestran como botones discretos. El dashboard permite revisar y retomar cierres. La acción destructiva sigue dentro del Historial y su tratamiento visual se reserva para 2C. Los textos y etiquetas identifican los estados independientemente del color.
- La cuadrícula de indicadores responde al ancho disponible. En pantallas angostas, el acceso, los paneles de Inicio y las acciones de cada cierre se apilan. Streamlit sigue gestionando la apertura y cierre de la barra lateral.
- El desglose usa la misma base para los dos orígenes, **pendientes de banco más pendientes de mayor** del mismo resultado. Se muestran los recuentos absolutos. Con total cero aparece un mensaje y, si falta el dato, se conserva el estado vacío. Las cuatro cifras principales mantienen sus fuentes originales.

### Actualización en la aplicación actual

1. Revisa el commit de la rama `tesoriq/ui-premium-fase-2` y las capturas con datos sintéticos. La aceptación en Streamlit Cloud queda pendiente de aprobación.
2. Con la autorización expresa de Angie, comprueba que la rama `tesoriq/estabilizacion-persistencia-contraste` aún apunta a `d58383f`. Usa ese commit como punto de retorno. El código desplegado previamente también está en [la rama de respaldo](https://github.com/angienazareth2017-glitch/ConciliacionApp/tree/tesoriq/respaldo-ui-d58383f).
3. Si la rama sigue en esa base, avánzala al commit de 2A mediante una actualización normal de Git. Si avanzó, repite la comparación y las pruebas antes de integrar. La app existente conserva su URL, archivo de entrada y configuración de acceso a PostgreSQL. [Actualización de Streamlit desde el repositorio](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/edit-your-app).
4. Abre la URL habitual y valida acceso, logo, Inicio, una conciliación histórica y Cerrar sesión. Si se necesitan datos de prueba, usa una cuenta y un cierre sintéticos. Registra el resultado en [PRUEBAS.md](PRUEBAS.md).

### Restauración

Si 2A causa una regresión, confirma qué commit está desplegado y solicita autorización para revertir esa integración. Si se incorporó como un solo commit, crea un commit de reversión de ese cambio sobre la rama activa, revísalo y publícalo en la misma rama. Si hay cambios posteriores, verifica el contenido de la reversión y conserva los cambios posteriores compatibles. Después, comprueba desde la misma URL el tema anterior, el acceso y el historial. La recuperación de la interfaz restaura código. PostgreSQL se gestiona por separado.

### Límites y siguientes entregas

Se conservan la barra superior y los controles nativos de Streamlit. El ajuste responsivo de las columnas, el formulario y el foco depende de algunos selectores del DOM de Streamlit. Los selectores y el aspecto visual deben revisarse al actualizar la dependencia. La validación cubre Chromium local y no sustituye la aceptación en la app desplegada o en navegadores móviles físicos.

La entrega **2B** abarcará Importación y Conciliaciones. La **2C** abarcará Historial, Reportes y Administración de usuarios. Ambas conservan el orden aprobado y quedan pendientes de ejecución.
