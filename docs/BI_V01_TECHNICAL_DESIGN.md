# Banking Intelligence V0.1 · Diseño técnico del piloto

**BI-02 · 29 de noviembre de 2026.** Angie aprobó la identidad y deduplicación, el perfil CSV inicial y la taxonomía con sus reglas de evidencia. [Registro de aprobación](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026). Los acuerdos funcionales [BI-001 a BI-014](DECISIONES.md#banking-intelligence) siguen vigentes. El piloto abarca una cuenta bancaria sintética en VES, tres modalidades de lectura, reglas deterministas locales y resultados en memoria. La implementación, la persistencia compartida, la edición de categorías y Cash Flow corresponden a etapas posteriores.

La base de la rama `tesoriq/banking-intelligence-v01` es [`d58383f`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/d58383f8807088f5016aa454d6c485e65d2573a5), último commit de la rama `tesoriq/estabilizacion-persistencia-contraste` verificado en GitHub. El registro aportado por la usuaria identifica esa rama y `aplicacion.py` para su app existente. El SHA que ejecuta el proceso de Streamlit Cloud carece de verificación independiente en este encargo. UI Premium continúa en su [rama propia](https://github.com/angienazareth2017-glitch/ConciliacionApp/tree/tesoriq/ui-premium-fase-2).

[Contrato de datos](BI_MOVEMENT_CONTRACT.md) · [Taxonomía y reglas](BI_CLASSIFICATION_TAXONOMY.md) · [Casos sintéticos](BI_TEST_CASES.md)

## Auditoría del modelo vigente

| Evidencia en el repositorio | Hallazgo | Implicación para BI |
| --- | --- | --- |
| [`Movimiento`, `Coincidencia` y `Resultado`](../conciliar.py) | `Movimiento` conserva origen, fecha, importe `Decimal` redondeado a centavos, descripción y referencia, moneda y un diccionario `datos`. Hay normalizaciones auxiliares de texto y referencia. El importador crea IDs por prefijo y posición en la secuencia de filas que recibe. | `B-00001` y `L-00001` identifican posiciones en una carga. El ID vuelve a aparecer en otros archivos y el ordinal puede diferir de la fila física del archivo. El objeto es útil para conciliación y para leer un cierre legado. |
| [`Resultado`](../conciliar.py) | Mantiene pares, sugerencias, pendientes de banco y libros, reversos, anulados en libros y avisos. Una sugerencia de conciliación puede pasar a par al aprobarla. Una coincidencia puede agrupar movimientos. | Los estados de conciliación y clasificación tienen ciclos separados. El cierre guarda resúmenes y filas del consolidado, con representación por filas de grupos. BI necesita referencias explícitas de miembro a miembro o de grupo para atribuir evidencia. |
| [Importación y serialización](../aplicacion.py) | CSV o Excel se lee con Pandas. El mapeo selecciona fecha, texto, referencia e importe o columnas de entrada y salida. La carga omite ceros, detecta saldos y conserva `datos` en memoria. El JSON guarda `id`, `origen`, `fecha`, `monto` como texto, `descripcion`, `referencia` y `moneda` en `movs_banco_raw` y `movs_libros_raw`. | El sufijo `raw` identifica aquí listas normalizadas, ya sin `datos`, archivo, hoja, lote, fila física, ID nativo del banco ni clave durable de cuenta. Una referencia almacenada pudo perder formato en la lectura original, por ejemplo ceros iniciales. Los campos faltantes se declaran como tales. |
| [Guardado, edición y reapertura](../aplicacion.py) | El cierre guarda `consolidado_rows`, contadores, tolerancia C2, saldos opcionales y texto del asistente cuando existe. La tabla exportable usa importes convertidos a `float`, marcas y naturaleza contable editables. Reabrir vuelve a conciliar el banco y el mayor serializados. | BI toma el efectivo del detalle bancario. Usa el consolidado solo para presentar contexto histórico si corresponde. Recalcular C1–C4 o leer la marca editable como un vínculo histórico produciría evidencia distinta de la disponible. |
| [Historial](../seguridad.py) y [SQL versionado](../migraciones/001_persistencia.sql) | `tesoriq.historial` guarda `payload` textual, con unicidad por `(usuario_id, id_cierre)`. Las consultas filtran por el usuario autenticado desde la aplicación. El esquema versionado carece de entidades de empresa y cuenta durables y de políticas de aislamiento por fila. | Un cierre se acota al propietario y a su ID. El piloto carga fixtures locales y recibe el propietario como metadato confiable. La autorización por empresa y el repositorio real necesitan otro diseño y aprobación. |

## Adaptadores de entrada propuestos

| Adaptador | Entrada, validaciones y resultado |
| --- | --- |
| `cierre` · M1 | Recibe una copia sintética del JSON y un contexto de propietario y cuenta asignados por el fixture. Valida listas, origen, fecha, moneda e importe explícitos. Conserva orden lógico e ID legado bajo `id_cierre`. Si solo hay resumen o consolidado y falta detalle bancario, devuelve «Cierre sin detalle» y cero movimientos para clasificación. Si hay banco y falta mayor, procesa el banco y marca evidencia contable ausente. Si una lista mezcla orígenes, retiene la fila como incidencia. Lee vínculos explícitos aportados por el fixture si pasan la validación. Para el JSON legado, evalúa vínculos con las reglas conservadoras de BI a partir de registros de ambos orígenes, con un perfil de interpretación explícito. Evita los valores por defecto de fecha, moneda e importe que utiliza la reapertura actual. |
| `extracto` · M2 y M3 | Primera prueba con CSV UTF-8 de formato explícito, mapeo versionado y convención de signos declarada. Calcula huella de bytes y preserva encabezados, ordinal lógico, localizador físico cuando se conoce, valores de origen y fecha o referencia sin normalizar. Acepta importe firmado o columnas separadas, si el perfil declara esa estructura. Separa saldos, filas vacías, ceros e inválidas, mostrando su conteo y motivo. Etiqueta y rechaza para clasificación las filas con moneda o formato incompatibles. |
| `mayor` · M1 y M2 | Lee extracto contable sintético normalizado del cierre o un CSV independiente que representa el mayor de SAP. Captura asiento, línea, código de cuenta, referencia bancaria explícita, fecha, importe, moneda y señal de anulación cuando está disponible. Un asiento con varias líneas conserva todas sus claves y se evalúa como evidencia. Si el mapeo y el vínculo son suficientes, añade evidencia al movimiento existente. El mayor solo puede producir evidencias o incidencias. |
| Perfil para otras fuentes | Compatibilidad futura con XLSX, exportaciones de SAP y bancos reales. El contrato prevé nombre de hoja, fila y perfil de separadores, fechas y signos. La validación de formatos adicionales queda fuera del piloto propuesto y los formatos de importación de Conciliaciones siguen su propio alcance. |

En archivo nuevo se conserva la fila original y, durante la sesión local, los bytes del fixture. En un cierre histórico, el máximo original disponible para BI es la copia del registro normalizado dentro del JSON. La interfaz deberá rotular «Detalle histórico normalizado» y mostrar los campos faltantes. Los campos financieros mal formados se aíslan por fila. Un archivo sin columnas esenciales, con mapeo ambiguo o con alcance incoherente se rechaza como lote. La propuesta registra la causa, el localizador y una indicación de corrección.

## Flujo y límites de integración

```mermaid
flowchart LR
    A["Cierre, extracto y mayor sintéticos"] --> B["Adaptadores de lectura"]
    B --> C["Identidad y procedencia en memoria"]
    C --> D["Vínculos contables y reglas locales"]
    D --> E["Detalle, sugerencias e incidencias"]
```

- El banco aporta los movimientos y el mayor aporta evidencia con vínculos separados. El repositorio de prueba es una proyección temporal común para las tres modalidades. El repositorio durable aprobado como visión funcional se diseñará en otra entrega.
- La coincidencia para evidencia contable no cambia el estado de conciliación. Un vínculo propuesto se acepta automáticamente como evidencia solo si hay una referencia bancaria explícita común, compatibilidad de moneda, fecha exacta, importe comparable exacto y un candidato válido único. El importe comparable corresponde a la línea de banco del mayor. La cuenta de contrapartida requiere evidencia en el mismo asiento. Si la relación es múltiple, necesita referencias explícitas de pertenencia, roles y sumas comparables. La V0.1 se limita a validar grupos ya explícitos del fixture. La tolerancia C2 y los cruces aproximados no se reutilizan.
- Para detectar una contradicción, puede haber una relación de referencia única y fiable que aún no habilite una homologación, por ejemplo por monto discrepante. Se arma una incidencia con ambos valores y se deja la propuesta en revisión. En caso de varias candidaturas débiles, se muestran como tales y la evidencia no sube la confianza.
- El piloto lee confirmaciones previas exclusivamente desde casos sintéticos de solo lectura. No corrige cierres de la app actual. La auditoría visible procede del lote, la fila, el vínculo, la regla, la versión del perfil y la versión de la taxonomía, sin registrar información de clientes.

## Correspondencia con las decisiones aprobadas

| Decisiones funcionales | Cobertura en la propuesta V0.1 | Etapa posterior |
| --- | --- | --- |
| BI-001 y BI-002 | Catálogo general versionado y sugerencias explicables sin guardar. | Personalización por empresa y revisión operativa. |
| BI-003, BI-004, BI-006 y BI-007 | Banco como fuente de efectivo, mayor como evidencia opcional y tres modalidades, con o sin cierre. | Adaptadores productivos y formatos adicionales. |
| BI-005 y BI-008 | Evidencias y versiones visibles. Vincular mayor en memoria conserva la identidad y el original de banco. | Repositorio durable, trazabilidad de cambios y operación entre sesiones. |
| BI-009 y BI-010 | Contrapartes y equivalencias sintéticas de lectura. | Maestros, homologación y permisos por empresa. |
| BI-011 y BI-012 | Confirmaciones previas sintéticas como contexto protegido. | Reutilización de patrones confirmados, clasificación manual individual y masiva. |
| BI-013 y BI-014 | Fuente, evidencia, regla y confianza cualitativa visibles. Las partidas resueltas sin clasificar siguen incluidas en el control de importes. | Integración con reportes cuando se apruebe su alcance. |

## Estructura Python propuesta

| Archivo futuro | Responsabilidad |
| --- | --- |
| `banking_intelligence/modelos.py` | Entidades inmutables y enums de alcance, movimiento, lote, procedencia, evidencia, vínculo, resultado e incidencia. |
| `banking_intelligence/adaptadores/cierre.py` | Traducir el esquema histórico en una lectura legada y expresar sus limitaciones. |
| `banking_intelligence/adaptadores/extracto.py` y `mayor.py` | Validar encabezados y mapas y traducir filas a originales bancarios y evidencias contables. |
| `banking_intelligence/identidad.py` | Registrar lotes, enlazar observaciones, deduplicar ocurrencias e identificar candidatos ambiguos dentro del mismo alcance. |
| `banking_intelligence/vinculos.py` | Verificar referencias, importes y grupos. Emitir evidencia elegible o discrepancias. |
| `banking_intelligence/taxonomia.py` y `reglas.py` | Catálogo y perfiles versionados, elegibilidad, precedencia, confianza y explicaciones sin red. |
| `banking_intelligence/piloto.py` | Orquestar una ejecución en memoria y devolver detalle, incidencias y conteos de control. |
| `tests/test_banking_intelligence.py` y `tests/fixtures/bi_v01/` | Materializar y automatizar los [casos de aceptación](BI_TEST_CASES.md). |

El futuro motor BI depende de los contratos de entrada, no de Streamlit ni de `conciliar.py`. La regresión del motor de conciliación se ejecuta en paralelo. Si se autoriza una interfaz local, su vista consumirá las salidas del piloto. La navegación productiva queda en el proyecto correspondiente.

## Decisiones y riesgos

| Decisión | Riesgo que controla | Estado y verificación |
| --- | --- | --- |
| Vincular explícitamente la cuenta sintética al cierre y al lote. Jerarquizar ID nativo, procedencia y candidato ambiguo. | Una referencia repetida podría ocultar un pago real o un lote solapado podría inflar las cifras. | Política aprobada para el piloto. Verificar cargas repetidas, perfiles de ID confiable y ambigüedad. |
| Aceptar perfiles CSV declarados y escala exacta de dos decimales para VES en el piloto. | Una referencia leída como número o un separador ambiguo puede cambiar el valor interpretado. | Perfil CSV inicial aprobado. Probar signos, valores inválidos y conservación del texto original. |
| Adoptar taxonomía, reglas de precedencia y categorías para comisiones, intereses, traspasos y reversiones. | Una descripción genérica o una cuenta contable errónea puede producir un falso positivo. | [Taxonomía y reglas de evidencia aprobadas](BI_CLASSIFICATION_TAXONOMY.md). Probar la clasificación y el tratamiento de contradicciones. |
| Mantener el reprocesamiento temporal y confinarlo a un propietario de prueba. | Trasladar el prototipo a datos de clientes sin identidad ni aislamiento durable expondría operaciones ajenas. | Antes de datos reales o escrituras, aprobar autorización por empresa, recuperabilidad, trazabilidad y repositorio. |
| Conservar la etapa de prueba de estabilización del roadmap. | La revisión documental o el tema visible pueden confundirse con aceptación operativa. | Registrar evidencia por requisito y entorno. La prueba de nube se hará únicamente con un entorno y alcance autorizados. |

## Criterios de aceptación

1. **Entrada y trazabilidad.** Las tres modalidades producen el detalle esperado de la misma cuenta VES. Cada partida señala procedencia y campos perdidos, y el mayor no añade efectivo. El resultado histórico solo-resumen permanece consultable como resumen.
2. **Identidad.** La recarga exacta conserva los IDs y los conteos. La identidad común demostrable entre modos produce una partida con más de una procedencia. Los pagos legítimos iguales se conservan. Un posible duplicado queda visible y separado de los totales de identidad resuelta.
3. **Clasificación.** Las reglas producen categorías, fuentes, evidencia y confianza reproducibles. Casos genéricos se mantienen visibles. Las contradicciones tienen dos evidencias trazables. Un enriquecimiento conserva el movimiento original y cualquier categoría confirmada en el fixture.
4. **Integridad.** Los importes y recuentos coinciden con el oráculo sintético, con controles separados para partidas de identidad no resuelta. Se verifica una regresión C1–C4 y ausencia de dependencias de red o escrituras del piloto. Se valida con fixtures aislados de Streamlit Cloud y Supabase.
5. **Aprobación.** La política de identidad, el perfil CSV inicial y la taxonomía con sus reglas de evidencia están aprobados. La implementación en la rama de trabajo queda pendiente de autorización. Los resultados previstos de BI son especificaciones de prueba. Se registrará la ejecución real cuando exista un motor. El [estado de EST-01 a EST-04](PRUEBAS.md#revisión-bi-02--29-de-noviembre-de-2026) se conserva por separado.
