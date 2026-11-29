# Requerimientos para las próximas etapas

## Cierre de estabilización

| ID | Requisito | Criterio de aceptación |
| --- | --- | --- |
| EST-01 | Registro de usuarios y cierres duradero | Crear dos usuarios ficticios, guardar un cierre, reiniciar la app de prueba en Streamlit Cloud y comprobar el acceso y el cierre con el mismo propietario. |
| EST-02 | Aislamiento y roles actuales | La segunda cuenta no ve, edita ni elimina el cierre ajeno. El perfil normal carece de acceso al panel Usuarios. La desactivación revoca una sesión abierta en la siguiente interacción. |
| EST-03 | Regresión funcional y visual | Importar banco y mayor sintéticos, reconciliar, guardar, reabrir el consolidado y descargar Excel. Verificar avisos y estados visibles, incluido el mapeo del estado en Usuarios. |
| EST-04 | Línea base recuperable | Registrar rama, commit y versión de dependencias del despliegue aprobado, conservar nota del respaldo más reciente y verificar la recuperación en un entorno autorizado. |

## Piloto de inteligencia bancaria

Requisitos propuestos para aprobación funcional. El primer piloto se limita a datos sintéticos de una cuenta en VES y lectura del historial.

| ID | Requisito | Criterio de aceptación |
| --- | --- | --- |
| IB-01 | Contrato de movimientos | Expresar origen, procedencia, titular o propietario autorizado, cuenta, fecha, moneda, importe firmado, descripción y referencia. Conservar el vínculo con el lote y el cierre cuando exista. Identificar los campos ausentes. |
| IB-02 | Identidad y duplicados | Identificador estable acotado por propietario y cuenta. Un mismo movimiento en dos cierres se cuenta una vez. Movimientos genuinamente repetidos conservan su identidad. Registros ambiguos se revisan. |
| IB-03 | Clasificación explicable | Taxonomía acordada para cobranzas y ventas, pagos, nómina, impuestos, comisiones, intereses, reversiones, traspasos internos y sin clasificar. Cada sugerencia muestra la regla y evidencia que la justifican. |
| IB-04 | Revisión y trazabilidad | Mostrar categoría propuesta y estado. Cuando se autorice escritura, conservar categoría previa y nueva, usuario, fecha, razón, versión de regla y movimiento. Los cierres originales deben seguir consultables. |
| IB-05 | Autorización | Un usuario solo puede consultar su alcance. El piloto usa datos sintéticos. Para clientes, la política por empresa y rol debe cubrir lectura, cambio, exportación y tareas en segundo plano con pruebas cruzadas. |
| IB-06 | Compatibilidad | Las pruebas de C1–C4 y de guardado y apertura pasan. Los registros heredados incompletos siguen visibles y se excluyen de agregaciones que requieren detalles. |

La referencia bancaria por sí sola no identifica todas las partidas. Si el origen no trae identificador estable, se debe aprobar una política que combine campos y distinga colisiones y repeticiones legítimas. Queda pendiente decidir si la primera lectura usa un adaptador del JSON del historial, un registro normalizado o una transición entre ambos.

## TESORIQ Cash Flow

| ID | Requisito propuesto | Criterio de aceptación |
| --- | --- | --- |
| CF-01 | Base de efectivo definida | Usar movimientos bancarios confirmados del período como base inicial. El mayor aporta clasificación y conciliación. Cada cifra puede explicarse desde sus movimientos, con fecha de corte y conceptos documentados. |
| CF-02 | Flujo por cuenta y moneda | Mostrar entradas, salidas, flujo neto y filtros. Aplicar el convenio de signos y validar `saldo inicial + flujo neto = saldo final` cuando existan saldos comparables. Indicar diferencias y períodos incompletos. |
| CF-03 | Transferencias y excepciones | Mostrar traspasos propios por cuenta y excluirlos del flujo externo consolidado cuando estén confirmados. Mantener comisiones e impuestos identificables. Distinguir reversiones, anulaciones, movimientos sin categoría y duplicados. |
| CF-04 | Multimoneda y precisión | Mantener valores originales, moneda y decimales. Usar fecha, fuente, tasa y política de redondeo aprobadas en cada conversión. Mostrar cuándo falta una tasa antes de consolidar. |
| CF-05 | Trazabilidad y exportación | Exportar detalle y totales que coincidan con la pantalla. Cada línea apunta a su movimiento fuente y a la versión de su categoría. |

Ejemplo sintético para validar flujo consolidado · cobro externo de 1.000 VES, comisión de 25 VES y traspaso propio de 200 VES entre dos cuentas. El flujo externo neto debe ser 975 VES. El traspaso aparece en ambas cuentas con signos opuestos y queda identificado como interno en el consolidado.
