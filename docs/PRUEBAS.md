# Evidencia y pruebas de TESORIQ PRO

## Entrega 2A · 29 de noviembre de 2026

Versión de revisión `tesoriq/ui-premium-fase-2`, basada en `d58383f`. Las pruebas usaron Python 3.12, Streamlit 1.67.0, Chromium 158 y un almacén SQLite en memoria. Las cuentas, los movimientos y los cierres fueron sintéticos.

| Comprobación | Resultado local |
| --- | --- |
| Regresión con AppTest | **6 de 6**. Incluye acceso y salida, estado de usuarios, permisos, revocación, aislamiento, navegación, mapeo CSV y XLSX, verificación de saldos, conciliación, guardado, reapertura y exportación. |
| Dashboard | Se comprobó que las métricas y cierres pertenecen a la cuenta autenticada. Con 12 pendientes de banco y 6 de mayor, las barras ocuparon el 66,7 % y el 33,3 % de la misma escala. Se comprobaron el resultado sin pendientes y la cuenta sin historial. Las acciones de Inicio abrieron un consolidado y retomaron un cierre. |
| Motor y seguridad | **4 de 4** casos sintéticos del motor, uno por regla C1–C4. Se comparó el código con la base y se verificó que los archivos del motor, tasas, seguridad y esquema son idénticos. También se comparó la estructura del flujo de autenticación y de 19 funciones de `aplicacion.py`. |
| Navegador al 100 % | Chromium a 1440×960, 1280×900, 768×1024, 390×844 y 320×810. Se comprobaron acceso e Inicio sin desbordamiento horizontal. A 390 px se abrió el menú lateral. En escritorio se comprobó el foco por teclado, la carga del logo y las fuentes Inter, Manrope y Material Symbols Rounded. |
| Contraste de texto medido | Etiquetas de acceso **13,92:1**, botón de entrada **5,58:1**, error de credenciales **6,38:1**, texto de apoyo de indicadores **8,85:1** y navegación futura **9,43:1**. Se calcularon sobre los colores renderizados de esos elementos. [Criterio WCAG](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) |
| Streamlit Cloud y PostgreSQL | Pendiente la aceptación de 2A. La revisión local utilizó datos de prueba en memoria. |

Las capturas comparativas de Acceso e Inicio usan las mismas cuentas, registros y resolución en ambas versiones. Se entregan también vistas de acceso, Inicio y menú a 390 px. El procedimiento para actualizar y restaurar la app está en [UI_UX_DESIGN_SYSTEM.md](UI_UX_DESIGN_SYSTEM.md).

## Cierre de estabilización · 28 de noviembre de 2026

La rama `tesoriq/cierre-estabilizacion` parte de `c3b5665`. El indicador de usuarios ahora convierte los booleanos `True` y `False` en «Activo» e «Inactivo». La regla de acceso y el estado que se guarda en la base siguen siendo los mismos.

### Resultados automatizados locales

Entorno verificado · Python 3.12.14, Streamlit 1.67.0, Pandas 3.1.1, openpyxl 3.1.5 y Psycopg 3.3.9. Las pruebas usan Streamlit AppTest y las consultas reales de la aplicación sobre un almacén SQLite en memoria. El adaptador convierte los valores de estado en booleanos como los de PostgreSQL. La suite no abre conexiones a Supabase ni a otra base desplegada.

| Caso en `tests/test_estabilizacion.py` | Antes de la corrección | Con la corrección |
| --- | --- | --- |
| Indicador Activo/Inactivo con ambos booleanos | Falló. La cuenta activa mostró un valor vacío en lugar de «Activo». | Pasó. Los dos estados se muestran con su etiqueta. |
| Roles, desactivación y reactivación | Pasó. | Pasó. El usuario normal carece de menú Usuarios. El administrador puede suspender y reactivar otra cuenta. Tras suspenderla, se revoca su sesión en la siguiente interacción y se rechaza un nuevo acceso. |
| Aislamiento de historiales | Pasó. | Pasó. La segunda cuenta y el administrador carecen de acceso al cierre del propietario en el historial. Las consultas acotadas a la identidad ajena no leen, actualizan ni borran ese cierre. |
| Importar, conciliar, guardar, reabrir y exportar | Pasó. | Pasó. Aviso de diferencia de saldos por 10 VES, importación CSV y XLSX, un cruce C1 y un pendiente bancario. Ambas cuentas entraron en sesiones nuevas. El propietario reabrió su cierre y el Excel conservó las dos referencias y sus marcas. |

Resultado total · **antes, 3 de 4; después, 4 de 4**. AppTest verificó el contenido de avisos y etiquetas. El contraste en el navegador y la persistencia ante un reinicio de Streamlit Cloud requieren la prueba manual. La comprobación local de acceso por usuario cubre los filtros de la aplicación. El esquema y los permisos efectivos de PostgreSQL en el despliegue quedan fuera de esta ejecución.

Para repetir la suite con la versión de AppTest que admite cargas de archivos, ejecuta desde la raíz del repositorio en un entorno local:

```text
python -m pip install -r requirements.txt "streamlit==1.67.0"
python -m unittest discover -s tests -v
```

### Estado de aceptación en Streamlit Cloud

| Requisito | Evidencia local | Estado en Streamlit Cloud |
| --- | --- | --- |
| EST-01 · Persistencia | Dos cuentas accedieron en sesiones nuevas y el propietario recuperó su cierre desde el almacén en memoria. | **Pendiente**. Falta reiniciar la app de prueba y confirmar el acceso de las dos cuentas y el cierre persistente. |
| EST-02 · Aislamiento y permisos | Pasaron los controles de lectura, edición y eliminación por propietario y los controles de rol y revocación. | **Pendiente**. Falta repetir las comprobaciones con el despliegue de prueba. |
| EST-03 · Regresión y contraste | Pasaron el flujo CSV/XLSX, la reapertura, la exportación y los estados booleanos. | **Pendiente**. Falta validar la interfaz y el flujo completo en el navegador contra la nueva rama. |

Sigue la [prueba guiada de aceptación](#prueba-guiada-de-aceptación-en-streamlit-cloud). El inicio de sesión reportado anteriormente corresponde a la rama de estabilización previa y es evidencia distinta de esta aceptación.

## Diagnóstico documental del 28 de noviembre de 2026

Línea base `dad62ec`. Las pruebas se ejecutaron desde el código de la rama de diagnóstico, en Python con Pandas 2.2.3 y openpyxl 3.1.5. Se usaron archivos sintéticos en memoria y llamadas locales a funciones del motor, importación y reporte. No se ejecutaron inicializaciones, migraciones ni escrituras en bases de datos.

| Prueba | Resultado observado |
| --- | --- |
| Sintaxis de los archivos Python versionados | Los ocho archivos se analizaron sin errores de sintaxis. |
| Motor frente a `main` | `conciliar.py` y `tasas.py` coinciden con la línea base de `main`. |
| C1 · fecha, monto y referencia | Un movimiento de 100 VES en cada origen se cerró con C1. |
| C2 · tolerancia | Igual importe con dos días de diferencia se cerró con C2. |
| C3 · aproximación | 300,00 y 300,50 VES con descripción equivalente produjeron una sugerencia C3. Pasó al conjunto de pares cerrados al aprobarla en memoria. |
| C4 · agrupación | Una entrada de 500 VES frente a dos movimientos por 220 y 280 VES generó una sugerencia C4. Pasó al conjunto de pares cerrados al aprobarla en memoria. |
| Carga CSV del banco y XLSX del mayor | Sin errores de carga. Dos filas bancarias y una del mayor dieron un C1 y una partida bancaria pendiente. |
| Clasificación y exportación | Una comisión por mantenimiento de −25 VES fue «Egreso Bancario - Comisiones y Servicios». Una comisión por financiamiento se clasificó como «Egreso Financiero - Comisiones e Intereses». El Excel generado se reabrió y contenía las dos referencias esperadas. |
| Tasa sintética | Con una tasa de 100 VES/USD, 1.000 VES equivalieron a 10,00 USD. |
| Fidelidad de movimientos serializados | El monto se conservó al volver a cargar una partida. La fila de origen de `Movimiento.datos` quedó fuera de la serialización. |
| Estado visual de usuarios | Se reprodujo que Pandas devuelve valores vacíos al aplicar el mapeo actual de enteros a una serie de booleanos `True` y `False`. |

Estas pruebas verifican los casos indicados. El diagnóstico actual no inspeccionó el catálogo, permisos ni datos de Supabase y no ejecutó pruebas contra la app desplegada.

## Evidencia de la etapa de estabilización

- PostgreSQL local con datos ficticios · se comprobó una sola alta inicial al lanzar dos solicitudes, migración de una base SQLite sintética, diez cuentas con historiales independientes, edición y eliminación individuales y persistencia tras reiniciar Streamlit.
- Streamlit local y Chromium · se comprobaron inicio y cierre de sesión, revocación de una cuenta desactivada y un mensaje controlado ante caída de la base. También se probaron el flujo de saldos opcionales y controles del editor del historial.
- Contraste en Chromium · el aviso «No hay conciliaciones recientes» registró 6,70:1 con el nuevo tema. La medición corresponde a ese aviso en el entorno local.
- Supabase y Streamlit Cloud · Angie mostró la preparación completada, la creación del rol dedicado y luego confirmó el inicio de sesión en TESORIQ. Eso acredita el recorrido reportado de acceso. No se ha recibido evidencia de reinicio, aislamiento o historial persistente en la nube.

## Prueba guiada de aceptación en Streamlit Cloud

Realiza este procedimiento desde el navegador cuando Angie autorice usar una app y una base de prueba con datos ficticios. En Streamlit Cloud, comprueba que el despliegue apunta a la rama `tesoriq/cierre-estabilizacion` y a `aplicacion.py`. Si la app instalada sigue la rama anterior, usa un despliegue de prueba para la nueva rama. La prueba requiere una cuenta administradora de TESORIQ y acceso al menú del despliegue para reiniciarlo. Registra la URL de prueba, el commit, la fecha y la hora de inicio. [Configuración de un despliegue de prueba](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

### 1. Prepara las dos cuentas y los archivos ficticios

- [ ] Entra como administrador de TESORIQ. En **Usuarios**, crea `est_prueba_a` y `est_prueba_b`, ambos con perfil **usuario**, nombres ficticios y claves privadas de al menos 10 caracteres. Si ya existen, crea otros nombres y anótalos para distinguir esta ejecución. Comprueba que ambos indiquen **Activo**. Mantenlos en ventanas de navegador distintas, por ejemplo una normal y otra privada, al probar sesiones simultáneas.
- [ ] Para el extracto, abre el Bloc de notas, pega las siguientes tres líneas y guarda como `banco_est.csv`. En **Guardar como**, elige **Todos los archivos** y **UTF-8**.

```csv
Fecha,Descripcion,Referencia,Monto
15/11/2026,Cobro ficticio,A001,1000
15/11/2026,Comision por mantenimiento,A002,-25
```

- [ ] Para el mayor, crea un libro de Excel. En la primera fila escribe los encabezados de la tabla y en la segunda sus valores. Guarda como `mayor_est.xlsx`.

| Fecha | Descripcion | Referencia | Monto |
| --- | --- | --- | --- |
| 15/11/2026 | Cobro ficticio | A001 | 1000 |

### 2. Crea el cierre desde la cuenta A

- [ ] Cierra la sesión administradora e ingresa como **A**. En **Importar**, elige **Extracto Bancario**, sube `banco_est.csv`, asigna **Fecha**, **Descripción**, **Referencia** y **Monto** a sus columnas y selecciona **Columna única (Monto firmado)**. Pulsa **Procesar e Importar al Sistema**. Deben importarse dos filas.
- [ ] Cambia a **Registro Contable**, sube `mayor_est.xlsx` y repite el mapeo. Debe importarse una fila. Si pruebas saldo inicial, activa la casilla, usa 1.000 VES en banco y 990 VES en mayor y confirma la captura. La advertencia debe mostrar una diferencia de 10 VES y permitir continuar.
- [ ] Ve a **Conciliación → Ejecutar Conciliación Completa**. Debes obtener **un cruce C1** para A001 y **un pendiente de banco** para A002 por −25 VES, clasificado como **Egreso Bancario - Comisiones y Servicios**. Guarda el resultado desde **Guardar en Historial** con el nombre `EST-PRUEBA-CIERRE-A`. En **Historial**, anota que el cierre se puede abrir.
- [ ] En otra sesión, inicia como **B** y entra en **Historial**. Debe verse vacío y el menú **Usuarios** debe estar ausente. Guarda o cierra la sesión de trabajo antes del reinicio.

### 3. Reinicia la app y verifica persistencia, permisos e interfaz

- [ ] En el panel de Streamlit Cloud, abre el menú **⋮ → Reboot** de la app de prueba, confirma y espera a que vuelva la pantalla de acceso. Anota la hora. Este paso reinicia la aplicación y puede interrumpir sesiones abiertas. [Cómo reiniciar la app](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/reboot-your-app)
- [ ] Entra de nuevo como **A**. Abre `EST-PRUEBA-CIERRE-A` desde **Historial**. Descarga el consolidado y verifica que el Excel contiene A001 y A002 con sus marcas. Usa **Retomar / Reabrir** y verifica que el motor vuelve a mostrar el cruce y el pendiente esperados.
- [ ] Entra como **B** después del reinicio. Debe poder entrar, ver su historial vacío y leer claramente el aviso «No hay conciliaciones recientes». El cierre de A no debe aparecer en los accesos del dashboard ni en Historial. B no debe ver acciones para editar, descargar o eliminar ese cierre.
- [ ] Abre una sesión de administrador independiente. Comprueba que su propio historial no incluye el cierre de A. En **Usuarios**, selecciona **B** y pulsa **Desactivar cuenta**. El indicador debe cambiar a **Inactivo**. Vuelve a la sesión abierta de B y cambia de sección. La siguiente interacción debe llevar a la pantalla de acceso. Una nueva entrada con la cuenta de B debe rechazarse.
- [ ] Reactiva **B** desde el panel administrador. Debe volver a aparecer **Activo** y B debe poder ingresar otra vez. Verifica que el cierre de A sigue disponible para A. Comprueba la legibilidad de los avisos, del formulario de acceso y de las dos etiquetas de estado en el navegador.

### 4. Registra el resultado

Marca cada requisito como **Pasó**, **Falló** o **Pendiente**. Guarda solo capturas con nombres ficticios y sin contraseñas, conexiones ni contenido de Secrets.

| Requisito | Evidencia que acredita la aceptación | Resultado observado |
| --- | --- | --- |
| EST-01 | A y B entraron después del reinicio. A recuperó el mismo cierre que guardó antes. | Pendiente |
| EST-02 | B y el administrador no vieron el cierre de A. El rol usuario carece del menú Usuarios. La desactivación revocó la sesión de B y la reactivación restableció su acceso. | Pendiente |
| EST-03 | CSV y XLSX se importaron con el mapeo indicado. Coincidieron la conciliación, la reapertura, el Excel y el aviso de saldos. Los estados Activo e Inactivo se leyeron correctamente. | Pendiente |

El banco de rendimiento versionado queda fuera de esta aceptación y no se ejecutó para 50.000 a 200.000 movimientos.
