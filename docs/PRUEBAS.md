# Evidencia y pruebas de TESORIQ PRO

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

## Aceptación pendiente en Streamlit Cloud

1. Registrar rama, commit y fecha de la prueba. Usar datos sintéticos.
2. Crear una segunda cuenta ficticia con perfil `usuario`. Desde la cuenta administradora, conciliar un CSV bancario con un XLSX del mayor y guardar un cierre.
3. Reiniciar la app de prueba. Confirmar que ambas cuentas pueden iniciar sesión y que solo el propietario abre, edita y descarga ese cierre.
4. Revisar el aviso del dashboard, el estado visible en Usuarios y la revocación de una sesión desactivada. Al comparar saldos de 1.000 VES y 990 VES, esperar una diferencia de 10 VES y una advertencia que permita continuar.
5. Registrar resultado esperado, resultado observado y evidencia para cada caso. Acreditar reapertura con anotaciones y casos con históricos sin detalle antes de usarlos en informes.

Los scripts de prueba automatizada y un flujo de CI quedan en el backlog. El banco de rendimiento versionado queda fuera de esta aceptación y no se ejecutó para 50.000 a 200.000 movimientos.
