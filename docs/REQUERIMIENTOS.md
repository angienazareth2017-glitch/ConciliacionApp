# Requerimientos para las próximas etapas

## Cierre de estabilización

| ID | Requisito | Criterio de aceptación |
| --- | --- | --- |
| EST-01 | Registro de usuarios y cierres duradero | Crear dos usuarios ficticios, guardar un cierre, reiniciar la app de prueba en Streamlit Cloud y comprobar el acceso y el cierre con el mismo propietario. |
| EST-02 | Aislamiento y roles actuales | La segunda cuenta no ve, edita ni elimina el cierre ajeno. El perfil normal carece de acceso al panel Usuarios. La desactivación revoca una sesión abierta en la siguiente interacción. |
| EST-03 | Regresión funcional y visual | Importar banco y mayor sintéticos, reconciliar, guardar, reabrir el consolidado y descargar Excel. Verificar avisos y estados visibles, incluido el mapeo del estado en Usuarios. |
| EST-04 | Línea base recuperable | Registrar rama, commit y versión de dependencias del despliegue aprobado, conservar nota del respaldo más reciente y verificar la recuperación en un entorno autorizado. |

## Banking Intelligence

Alcance funcional aprobado en [BI-001 a BI-014](DECISIONES.md#banking-intelligence), pendiente de implementación. Estos criterios definen qué se comprobará cuando se autorice cada etapa. El piloto inicial usa **datos sintéticos, una cuenta bancaria en VES y clasificación de solo lectura**, sin servicios externos de IA ni cambios en el motor de conciliación.

| ID | Requisito | Criterio de aceptación |
| --- | --- | --- |
| IB-01 | Contrato de movimientos | Conservar empresa, cuenta, fecha, moneda, importe firmado, descripción y referencia del banco. Registrar origen, lote, fila y cierre cuando existan. El dato original sigue consultable y se indican los campos ausentes. |
| IB-02 | Identidad y deduplicación | Un movimiento bancario identificado en dos lotes, modalidades o cierres tiene una identidad única. La recarga conserva el número de movimientos. Dos partidas genuinas de la misma fecha y monto se conservan. Una identidad ambigua requiere revisión. |
| IB-03 | Clasificación explicable | Probar categorías como cobranzas, pagos, nómina, impuestos, comisiones, intereses, reversiones y traspasos. La empresa puede adaptar el catálogo cuando se habilite esa función. Cada sugerencia muestra fuente, evidencia, regla y confianza cualitativa. La evidencia insuficiente deja el movimiento como «Sin clasificar». |
| IB-04 | Revisión, contradicciones e historial | Mostrar la sugerencia, la categoría confirmada, si existe, y el estado de conciliación por separado. Una discrepancia entre banco y mayor queda identificada. Volver a clasificar o enriquecer mantiene la categoría confirmada hasta que el usuario revise y apruebe el cambio. |
| IB-05 | Autorización por empresa | Una cuenta de usuario solo accede a los movimientos, maestros, reglas privadas, homologaciones e historial confirmado de su empresa autorizada. Probar dos empresas sintéticas antes de habilitar uso por empresa y validar permisos de lectura, edición y exportación. |
| IB-06 | Compatibilidad con conciliación | Mantener las pruebas existentes de C1–C4, guardado y reapertura. Los cierres heredados sin detalle siguen disponibles como resúmenes y quedan fuera de cálculos por movimiento. |
| IB-07 | Modalidades y repositorio central | Los casos sintéticos reusan un cierre, cargan extracto y mayor sin cierre y cargan solo extracto. En la etapa de persistencia, las tres modalidades alimentan el mismo repositorio. El mayor aporta evidencia sin dar de alta un movimiento de efectivo por sí solo. |
| IB-08 | Mayor opcional y enriquecimiento posterior | Un movimiento cargado solo desde el banco puede recibir evidencia del mayor más adelante. Su identificador, monto, fecha y registro original siguen disponibles, sin crear otra partida ni duplicar el vínculo al volver a cargar el mayor. |
| IB-09 | Contrapartes y homologación | Cada empresa puede administrar su maestro de contrapartes y definir sus equivalencias de cuentas contables a categorías financieras. Probar que el mismo alias o código contable puede tener una configuración distinta en dos empresas sin interferencia. |
| IB-10 | Reutilización del historial | Solo una clasificación confirmada por un usuario autorizado puede alimentar un patrón reutilizable. El patrón se busca dentro de la misma empresa. Se conserva la fuente de la sugerencia y las sugerencias sin confirmar quedan fuera del historial reutilizable. |
| IB-11 | Clasificación manual individual y masiva | La operación individual afecta el movimiento seleccionado. La operación masiva muestra el conjunto y requiere confirmación. Si existen categorías confirmadas, se distinguen para revisión. Cada cambio autorizado conserva usuario, fecha, valores anterior y nuevo, razón y referencia al movimiento. |
| IB-12 | Visibilidad de movimientos sin clasificar | El análisis muestra cantidad e importe de «Sin clasificar». Un movimiento sin categoría sigue incluido en los totales aplicables y puede localizarse en el detalle. Clasificarlo redistribuye los importes por categoría sin cambiar el total del conjunto. |

La referencia bancaria por sí sola no identifica todas las partidas. Queda pendiente definir el identificador por empresa y cuenta, el tratamiento de duplicados ambiguos y la transición del JSON del historial al repositorio central. El [alcance funcional](BANKING_INTELLIGENCE.md) describe cada modalidad y sus dependencias.

### Aceptación del piloto de solo lectura

- Verificar casos sintéticos de una cuenta en VES con una conciliación existente, con extracto y mayor y con extracto únicamente.
- Incluir un movimiento repetido entre modalidades, dos movimientos legítimos con monto y fecha iguales, una descripción genérica y una discrepancia entre fuentes. Esperar, respectivamente, una identidad, dos identidades, «Sin clasificar» y «Requiere revisión».
- Mostrar la explicación de una sugerencia con evidencia suficiente. Probar que la categoría confirmada del caso de ejemplo se conserva al agregar nueva evidencia.
- Mantener las sugerencias, la evidencia y los conteos en la lectura del piloto. Las escrituras al repositorio, las ediciones masivas y el guardado de patrones requieren una etapa posterior.

## TESORIQ Cash Flow

| ID | Requisito propuesto | Criterio de aceptación |
| --- | --- | --- |
| CF-01 | Base de efectivo definida | Usar los movimientos de efectivo del extracto bancario deduplicados del período, incluidos los que carezcan de categoría según el alcance del análisis. El mayor aporta contexto contable y conciliación. Cada cifra puede explicarse desde sus movimientos, con fecha de corte y conceptos documentados. |
| CF-02 | Flujo por cuenta y moneda | Mostrar entradas, salidas, flujo neto y filtros. Aplicar el convenio de signos y validar `saldo inicial + flujo neto = saldo final` cuando existan saldos comparables. Indicar diferencias y períodos incompletos. |
| CF-03 | Transferencias y excepciones | Mostrar traspasos propios por cuenta y excluirlos del flujo externo consolidado cuando estén confirmados. Mantener comisiones e impuestos identificables. Distinguir reversiones, anulaciones, movimientos sin categoría y duplicados. |
| CF-04 | Multimoneda y precisión | Mantener valores originales, moneda y decimales. Usar fecha, fuente, tasa y política de redondeo aprobadas en cada conversión. Mostrar cuándo falta una tasa antes de consolidar. |
| CF-05 | Trazabilidad y exportación | Exportar detalle y totales que coincidan con la pantalla. Cada línea apunta a su movimiento fuente y a la versión de su categoría. |

Ejemplo sintético para validar flujo consolidado · cobro externo de 1.000 VES, comisión de 25 VES y traspaso propio de 200 VES entre dos cuentas. El flujo externo neto debe ser 975 VES. El traspaso aparece en ambas cuentas con signos opuestos y queda identificado como interno en el consolidado.
