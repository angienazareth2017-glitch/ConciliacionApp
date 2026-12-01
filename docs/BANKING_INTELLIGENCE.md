# Banking Intelligence en TESORIQ PRO

**Estado funcional:** BI-001 a BI-014 aprobadas. **Estado técnico:** implementación pendiente. El [registro de decisiones](DECISIONES.md#banking-intelligence) recoge las aprobaciones. Los [requisitos de aceptación](REQUERIMIENTOS.md#banking-intelligence) permiten probarlas cuando se autorice la implementación.

## Qué aporta el módulo

Banking Intelligence clasifica movimientos bancarios y explica cada sugerencia. El **extracto bancario** es la fuente primaria del movimiento de efectivo. El **mayor analítico** aporta contexto, como la cuenta contable o la contraparte. Sus asientos sirven de evidencia para el movimiento bancario y no se contabilizan como entradas o salidas adicionales. El catálogo parte de categorías financieras generales que cada empresa podrá adaptar.

La clasificación puede hacerse con o sin un cierre formal de conciliación. Una partida puede estar pendiente de conciliación y tener una categoría confirmada, o estar conciliada y seguir sin clasificar. Los dos estados se muestran por separado.

## Tres modalidades aprobadas

| Modalidad | Entrada y resultado esperado |
| --- | --- |
| **1. Reutilizar una conciliación existente** | Leer los movimientos bancarios guardados e incorporar evidencia del mayor cuando exista una relación disponible. Conservar la referencia al cierre, sin alterar su resultado. Si el cierre contiene solo un resumen, mostrar que carece de detalle y dejarlo fuera de los cálculos por movimiento. |
| **2. Cargar extracto y mayor por separado** | Incorporar movimientos de efectivo desde el extracto y asociar evidencia del mayor analítico. La carga del mayor puede hacerse inicialmente o después. El vínculo se propone solo cuando la evidencia lo sustente. El proceso no requiere cerrar una conciliación. |
| **3. Cargar solo el extracto** | Incorporar movimientos de efectivo y sugerir categorías únicamente cuando la descripción, la referencia u otra evidencia autorizada alcance para justificarlas. Si el texto es genérico, el movimiento queda visible como «Sin clasificar». Se puede enriquecer con el mayor en una etapa posterior. |

Las tres modalidades deberán alimentar **un repositorio central de movimientos**. Un movimiento bancario puede vincularse a varias fuentes, lotes o cierres conservando una sola identidad. Tanto el registro original del banco como la evidencia contable se preservan. Si un vínculo es ambiguo o las fuentes discrepan, se deja constancia y se solicita revisión.

## Identidad, procedencia y enriquecimiento

- Acotar la identidad a la empresa y la cuenta bancaria. Conservar la moneda, el origen, el lote o cierre, el identificador de la fuente cuando exista y la referencia a la fila original. Queda pendiente aprobar la representación de estos campos y la estrategia para fuentes sin un identificador estable.
- Si el mismo movimiento aparece en un cierre guardado y luego en una carga directa, usar la evidencia de identidad para asignarle un único registro. Volver a cargar el mismo archivo o mayor no debe agregar nuevos movimientos ni duplicar vínculos. Una coincidencia de monto y fecha, por sí sola, puede corresponder a dos pagos legítimos.
- Al enriquecer posteriormente, agregar la evidencia contable al registro existente. Conservar fecha, monto, moneda y descripción originales y dejar visible la procedencia de cada dato. Si hay múltiples candidatos o una discrepancia material, mantenerlos para revisión y evitar fusiones automáticas.
- Conservar la separación entre la categoría sugerida, la categoría confirmada y el estado de conciliación. Una nueva evidencia o una nueva regla puede motivar una revisión. Para modificar una categoría confirmada se necesita una acción explícita del usuario y un registro del cambio.

## Evidencia para clasificar

| Fuente | Uso previsto |
| --- | --- |
| Descripción o referencia bancaria | Sugerencia determinista cuando hay señales específicas. Un texto genérico como «Transferencia» puede ser insuficiente. |
| Mayor analítico vinculado | Contexto contable y aplicación de la homologación de cuentas a categorías. El vínculo debe poder explicarse y conservarse como evidencia. |
| Maestro de contrapartes | Reconocer alias y relacionar movimientos con una contraparte autorizada de la empresa. La contraparte aporta contexto y se conserva por separado de la categoría. |
| Historial confirmado | Reutilizar patrones de clasificaciones confirmadas por usuarios de esa empresa. Las sugerencias sin confirmar no forman parte del conjunto reutilizable. |
| Decisión manual | Clasificar un movimiento o un conjunto seleccionado. Para la operación masiva se debe mostrar el conjunto afectado y respetar la revisión de clasificaciones confirmadas. |

Cada sugerencia muestra **fuente, evidencia concreta y confianza cualitativa**, con una explicación de la regla aplicada. Los niveles y su precedencia se deben especificar antes de implementar. Una evidencia insuficiente o contradictoria se mantiene disponible para revisión. Los informes conservan una categoría visible **Sin clasificar** y contabilizan sus importes en el total del conjunto analizado, aplicando los filtros y el tratamiento de efectivo que correspondan. Los patrones históricos y las reglas privadas pertenecen a una sola empresa.

## Piloto inicial y dependencias

El piloto se limita a **datos sintéticos, una cuenta bancaria en VES y clasificación de solo lectura**, con reglas deterministas locales. Puede usar ejemplos sintéticos de las tres modalidades para evaluar procedencia, evidencia y comportamiento ante duplicados. La clasificación individual o masiva, los maestros editables, los patrones privados almacenados y las cargas que escriban en el repositorio se incorporarán cuando se autoricen esas etapas.

1. **Cerrar la estabilización.** Registrar la aceptación de EST-01, EST-02 y EST-03 en Streamlit Cloud. Aprobar la taxonomía inicial, las reglas de evidencia y casos sintéticos con resultados esperados.
2. **Diseñar identidad y procedencia.** Definir cómo leer los cierres, importar fuentes, representar vínculos bancarios y contables y resolver cargas repetidas o ambiguas. Especificar la autorización por empresa antes de manejar datos de clientes o guardar configuraciones privadas.
3. **Habilitar enriquecimiento y revisión.** El maestro de contrapartes y la homologación dependen del alcance por empresa. La clasificación manual y el aprendizaje histórico dependen de permisos y trazabilidad de confirmaciones y cambios. El clasificador del piloto funciona sin servicios externos de IA.
4. **Preparar Cash Flow.** Incluir los movimientos bancarios deduplicados, conservar visibles los importes sin clasificar y registrar aparte la evidencia del mayor. Aprobar el tratamiento de transferencias internas, saldos y conversiones antes de producir cifras por empresa.

La implementación y los cambios de persistencia requieren autorización técnica por separado. Consulta el [roadmap](ROADMAP.md) y el [backlog](BACKLOG.md).
