# Evidencia y pruebas de TESORIQ PRO

## BI-05B · Vista histórica en la aplicación

Pasaron **63 pruebas locales** con la opción de PostgreSQL habilitada. Incluyen las 52 de BI-05A, nueve de la vista autenticada y dos en un PostgreSQL 17.12 temporal. Se ejecutaron únicamente cierres sintéticos. [Resultados, reproducción y pendientes de nube](BI_V01_HISTORIAL.md#configuración-local-y-pruebas)

## BI-05A · Integración histórica local

Se repitieron las 38 pruebas de BI-04. En la rama independiente pasaron 52 pruebas, incluidas 13 de lectura y aislamiento en SQLite en memoria y una de columna numérica. En Chromium 158 se recorrieron las tres modalidades y se comprobó el orden ascendente por importe. La evidencia de EST-01 a EST-04 en nube conserva la situación documentada. [Controles y resultados](BI_V01_INTEGRATION_REPORT.md#pruebas-y-controles)

## BI-04 · Laboratorio experimental

Validación local en Python 3.12.14 y Streamlit 1.67.0. Los datos son las muestras sintéticas de BI-03. La interfaz no se desplegó.

| Comprobación | Resultado |
| --- | --- |
| Regresión de BI-03 y aplicación base | **33 de 33**. Pasaron T01–T24, C1–C4 y las cinco pruebas de estabilización existentes. |
| Vista y controles decimales | **Pasó en AppTest.** M1, M2 y M3 muestran los conteos, entradas y controles firmados del oráculo. |
| Identidad ambigua | **Pasó en AppTest y Chromium.** En el ejemplo T08 aparece BN-001 por 1.000,00 VES con el candidato B-00001. Se conservan los 4 movimientos y 785,00 VES de M1. |
| Tabla filtrable | **Pasó en AppTest y Chromium.** Filtros de estado, sentido y referencia, resultado vacío y preservación de la referencia textual `0007`. Los indicadores conservan el alcance de la muestra completa. |
| Sugerencia, confirmación y conciliación | **Pasó en AppTest y Chromium.** La contradicción de M2 conserva dos fuentes. La sugerencia de cobranza muestra regla y confianza alta con confirmación pendiente. Se verificó ausencia de controles de carga, edición y confirmación. |
| Navegador | **Pasó en Chromium 158.** Escritorio de 1440×1050 y móvil de 390×844. Se comprobaron el logo oficial, las fuentes locales, la disponibilidad del control para abrir la barra lateral en móvil, la ausencia de solicitudes HTTP externas durante el recorrido y la separación de las secciones de evidencia. |

Resultado combinado **38 de 38**. Las capturas muestran el resumen y la evidencia de M2, el solapamiento sintético en M1 y la vista móvil. Los controles de estabilización en nube conservan su evaluación previa. [Guía del laboratorio](BI_V01_LAB.md)

## Revisión BI-02 · 29 de noviembre de 2026

La rama que figura en el registro de Streamlit Cloud es `tesoriq/estabilizacion-persistencia-contraste`, con entrada `aplicacion.py`. GitHub mostró `d58383f` como último commit. La captura de Inicio y las vistas aportadas por Angie evidencian acceso, navegación, tema oscuro y visualización de un consolidado histórico existente. Ese recorrido parcial no identifica el SHA servido por el proceso, ni demuestra un reinicio controlado o una regresión completa.

| Requisito | Evidencia revisada | Estado de aceptación |
| --- | --- | --- |
| EST-01 · Persistencia | Se documentaron pruebas locales de persistencia y se observa un cierre existente en la app. | **Pendiente en nube.** Falta mostrar el mismo cierre sintético y el acceso de las dos cuentas después de un reinicio controlado. |
| EST-02 · Aislamiento y roles | La suite local comprueba filtros de lectura, edición y borrado por propietario, acceso al panel por rol y revocación. | **Pendiente en nube.** No consta el recorrido acreditado con las cuentas ficticias A, B y administrador ni la revocación. |
| EST-03 · Regresión y contraste | La suite local comprueba importación CSV/XLSX, aviso de saldos, guardado, reapertura, exportación y estados booleanos. Las capturas muestran funcionamiento parcial del acceso, navegación y consulta del consolidado. | **Parcial en nube.** Falta ejecutar y registrar el recorrido completo con archivos sintéticos, Excel y ambos estados. |
| EST-04 · Línea base recuperable | La rama y el commit de referencia están registrados. Hay [respaldo del código](https://github.com/angienazareth2017-glitch/ConciliacionApp/tree/tesoriq/respaldo-ui-d58383f) y [reversión visual preparada](https://github.com/angienazareth2017-glitch/ConciliacionApp/tree/tesoriq/restauracion-ui). | **Parcial.** Falta inventario efectivo de dependencias del entorno desplegado, evidencia de una copia de datos y restauración acreditada en un entorno autorizado. La preparación del retorno de interfaz se refiere al código. |

Se repitió `python -m unittest discover -s tests -v` en la base `d58383f` con Python 3.12 y Streamlit 1.67.0. Pasaron **5 de 5** pruebas locales con datos sintéticos y SQLite en memoria como doble de pruebas. Los cuatro casos unitarios sintéticos de las reglas C1–C4 también se ejecutaron localmente. Esta revisión no ejecutó pruebas en Streamlit Cloud, ni se conectó a PostgreSQL desplegado, ni reinició o restauró un entorno. La [guía histórica](#prueba-guiada-de-aceptación-en-streamlit-cloud) se conserva como referencia de evidencias a obtener, sujeta al alcance que se autorice para el entorno actual.

Para BI-02 se verificaron la aritmética del oráculo sintético y la coherencia de referencias de categorías y reglas. Los 24 [casos BI](BI_TEST_CASES.md) fueron ejecutados localmente durante BI-03. [Resultados individuales y regresión](BI_V01_PILOT_REPORT.md#resultados-individuales). Ninguna prueba de BI-03 cambia el estado de EST-01 a EST-04.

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
