# Contrato de movimientos · Banking Intelligence V0.1

**BI-02 · Política de identidad y deduplicación aprobada.** [Registro de aprobación](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026). El contrato es lógico. Sus objetos viven en memoria durante el piloto. El [diseño técnico](BI_V01_TECHNICAL_DESIGN.md) y los [casos](BI_TEST_CASES.md) especifican los límites y el resultado verificable.

## Alcance y registros de entrada

| Entidad | Campos propuestos | Restricciones |
| --- | --- | --- |
| Contexto | `propietario_id`, `empresa_id`, `cuenta_id`, `moneda`, `contexto_version` | `propietario_id` es obligatorio y procede del contexto confiable de ejecución. Se prueba con una cuenta `CTA-SIM-01` en VES por ejecución. `empresa_id` admite nulo en la cuenta individual y queda reservado para una autorización futura. El nombre o alias bancario y el contenido de la fila jamás conceden acceso. |
| Lote | `lote_id`, `tipo_fuente`, `modalidad`, `sha256_fuente`, `perfil_id`, `perfil_version`, `huella_mapeo`, `nombre_visible`, `alcance`, `id_cierre`, `estado` | `tipo_fuente` toma `extracto`, `mayor` o `cierre`. Modalidad M1, M2 o M3 describe la operación y queda fuera de la identidad. El nombre del archivo es informativo. La huella de la fuente se obtiene de los bytes originales del archivo o del snapshot completo del cierre sintético. La deduplicación histórica aplica una huella separada al detalle normalizado. `id_cierre` se exige para el lote histórico. |
| Observación de origen | `observacion_id`, `lote_id`, `lado`, `ordinal`, `hoja`, `fila_fisica`, `id_legado`, `registro_original`, `calidad`, `campos_faltantes` | El ordinal lógico es base 1 y estable para la misma fuente. Hoja y fila física son opcionales y se registran solo si se conocen. Un registro con CSV multilínea puede tener un rango de líneas físicas. `calidad` indica `fila_original` o `historica_normalizada`. Un cierre normalizado solo aporta posición del arreglo e ID legado. |

Para archivos del piloto, `registro_original` conserva valores tal como los entrega el lector de celdas o campos, con cadenas, blancos y ceros iniciales. Los bytes del fixture quedan disponibles en memoria y permiten comprobar su integridad. Para el histórico, se conserva una copia del objeto JSON de movimiento que se recibió. En ambos casos se generan campos interpretados por separado y se distinguen ausente, vacío e inválido.

## Movimiento, vínculo y evidencia

| Campo del movimiento bancario | Tipo lógico | Regla de integridad |
| --- | --- | --- |
| `movimiento_id` | Identificador opaco | Único dentro del alcance de propietario, empresa si aplica y cuenta. Persiste dentro de la ejecución ante recarga y enriquecimiento. |
| `propietario_id`, `empresa_id`, `cuenta_id` | IDs opacos o empresa nula | Mismo alcance en movimiento, observaciones, vínculos y evidencias. El piloto sintético también prueba rechazo de un cierre de otro propietario. |
| `id_banco`, `id_banco_espacio` | Texto opaco, opcional | Preservar la cadena exacta. Solo actúa como clave fuerte si el perfil documenta estabilidad y unicidad en el alcance. La ubicación de un archivo y el número de referencia visible no cuentan como ID nativo automático. |
| `fecha_operacion`, `fecha_valor` | Fecha ISO, segunda opcional | `fecha_operacion` es obligatoria. El perfil decide el formato de entrada. La fecha de cierre no sustituye una fecha ausente. |
| `moneda`, `importe` | `VES` y `Decimal` firmado | Positivo es entrada y negativo es salida de la cuenta bancaria. JSON ilustrativo usa texto decimal canónico con punto y dos dígitos fraccionarios, por ejemplo `"-15.00"`. Preservar el valor fuente. Rechazar valor no finito, datos con precisión no representable a dos decimales y moneda incompatible. Cero, fila vacía y saldo se registran fuera del conjunto de movimientos, con su motivo. |
| `descripcion_original`, `referencia_original` | Texto o nulo | Provenientes del banco o de su detalle histórico normalizado. La búsqueda puede usar una derivación normalizada versionada sin eliminar ceros significativos ni reemplazar la evidencia. |
| `origen_primario`, `observaciones_ids`, `vinculos_ids` | Referencias | La procedencia apunta a observación, lote o cierre. El banco directo y el lado bancario del cierre son las únicas fuentes del efectivo. Cada asociación contable se agrega por referencia separada. |
| `estado_identidad` | Enum | `resuelta` o `requiere_revision`. Desde un lote aislado una ocurrencia válida es resuelta dentro del piloto. Si un lote nuevo presenta un posible solapamiento, las filas nuevas en duda quedan en revisión y el movimiento ya admitido sigue visible. |
| `estado_conciliacion` | Enum | `sin_evaluar`, `pendiente`, `conciliado`, `revertido` o `desconocido`. El estado solo se asigna si la entrada trae evidencia explícita y atribuible. El dominio BI produce sugerencias de clasificación independientemente. |

**Evidencia contable.** `evidencia_contable_id`, `observacion_id`, alcance, `asiento_id`, `linea_id`, cuenta contable, fecha o fecha del asiento, moneda, referencia, importe original y, cuando existe un perfil de signo declarado, `importe_comparable_ves` de la línea bancaria. El rol de línea indica `banco_contable`, `contrapartida` u `otro`. La homologación usa la contrapartida confiable, no la línea genérica de banco. Asientos anulados o sin referencias suficientes se conservan como contexto o incidencia. El saldo contable del asiento y la suma de sus débitos y créditos carecen de equivalencia automática con efectivo.

**Vínculo.** `vinculo_id`, `movimiento_ids`, `evidencia_ids`, cardinalidad, `regla_vinculo_id`, versión, `estado` (`verificado`, `candidato`, `contradictorio`) y causas. Una clave canónica ordena conjuntos de miembros y el tipo de vínculo. Así una recarga reconoce el mismo vínculo. Los grupos explícitos se representan como conjuntos, con roles e importes comparables balanceados. Su existencia no distribuye importes por categoría. Una evidencia final de un grupo solo aplica a una partida si el fixture acredita la atribución y la categoría única de esa partida.

**Hallazgo de clasificación.** `movimiento_id`, `taxonomia_version`, `regla_id`, `regla_version`, `categoria_sugerida_id` o nulo, `categoria_confirmada_id` o nulo, `resultado_evaluacion`, `confianza` (`alta`, `media`, `baja` o `sin_evidencia`), `evidencias` e `incidencias`. El estado de confirmación se expresa aparte (`sin_confirmacion` o `confirmada`). La evaluación puede ser `sugerida`, `sin_clasificar` o `requiere_revision`. Cada evidencia tiene fuente, observación o vínculo, campo, señal observada, interpretación y explicación. Cada incidencia incluye código, causa y localizadores de los registros afectados. El piloto consume confirmaciones solo desde fixtures.

Ejemplo de proyección sintética. La referencia conserva el cero inicial.

```json
{
  "movimiento_id": "MOV-SIM-007",
  "propietario_id": "PERSONA-SIM-A",
  "empresa_id": null,
  "cuenta_id": "CTA-SIM-01",
  "fecha_operacion": "2026-01-09",
  "moneda": "VES",
  "importe": "-15.00",
  "descripcion_original": "Comisión mantenimiento cuenta",
  "referencia_original": "0007",
  "origen_primario": "extracto",
  "observaciones_ids": ["OBS-SIM-EX-007"],
  "vinculos_ids": [],
  "estado_identidad": "resuelta",
  "estado_conciliacion": "sin_evaluar",
  "clasificacion": {
    "resultado_evaluacion": "sugerida",
    "categoria_sugerida_id": "SAL.OPE.GSB.COM",
    "categoria_confirmada_id": null,
    "confianza": "media",
    "regla_id": "R-COM",
    "regla_version": "0.1",
    "taxonomia_version": "0.1",
    "evidencias": [
      {"fuente": "extracto", "observacion_id": "OBS-SIM-EX-007", "campo": "descripcion_original", "senal": "Comisión mantenimiento cuenta", "explicacion": "Tarifa bancaria de mantenimiento con cargo en cuenta"}
    ]
  }
}
```

## Política aprobada de identidad y deduplicación

### Claves y resolución

1. **Mismo lote.** Para archivos, la clave usa alcance, tipo de fuente y SHA-256 de los bytes. Para M1 usa alcance, tipo de fuente, ID de cierre y huella de las listas normalizadas del snapshot, excluyendo los campos editoriales. Mismo lote, mismo perfil y mismo mapeo recuperan las observaciones por su ordinal sin crear movimientos. Renombrar el archivo no cambia la clave. Si los mismos bytes llegan con otro mapeo, se informa `mapeo_en_conflicto` y se detiene esa incorporación. Cambios de etiqueta, contadores o consolidado editable de un cierre tampoco modifican las observaciones.
2. **ID nativo confiable.** Clave de alcance, espacio de identificadores del proveedor e ID bancario. La coincidencia se verifica contra moneda, fecha de operación e importe firmado. Se incorpora una observación al movimiento existente si los campos de control concuerdan y el ID cumple el perfil. Dos IDs nativos distintos del mismo proveedor y espacio se conservan, aun con fechas, importes y textos iguales. Un ID nuevo frente a un registro anterior sin ID o con un espacio distinto pasa a correspondencia explícita o candidaturas. Si el mismo ID se repite en un lote con ordinales distintos, se aíslan todas sus ocurrencias nuevas antes de admitir el lote. Si el control difiere entre lotes, la nueva observación va a revisión y se conserva el representante aceptado. Una fila observada puede conservar un original distinto sin reescribir el original principal.
3. **Correspondencia explícita.** Sin ID confiable del lado legado, una atribución verificable puede unir un ordinal de cierre con una fila bancaria. En el piloto esa correspondencia se suministra como fixture auditado, ligado al propietario, cuenta y versiones de las dos fuentes, con la comparación de campos de control. No se deriva de `B-00001`, del consolidado ni de una coincidencia C1. Si hay conflicto, se conserva la incidencia para revisión.
4. **Candidaturas.** Fecha, moneda e importe exactos delimitan candidatos entre lotes de la misma cuenta. Referencia y descripción sirven para explicar el candidato. No autorizan la fusión. Dos ocurrencias distintas del mismo archivo sin ID fuerte se conservan aun si son idénticas. Una observación nueva de un lote distinto con candidato no resuelto se mantiene separada y visible. Si varios movimientos del banco ya admitidos coinciden, se muestran todos los candidatos. En el caso de un lote completamente nuevo sin candidatos se admiten las filas válidas como ocurrencias independientes.

Generar IDs locales con UUIDv5 y un espacio fijo para V0.1. Serializar la clave tipada como JSON canónico UTF-8, con claves ordenadas y separadores fijos. La primera clave aceptada del movimiento se usa para emitir su ID y las restantes se guardan como correspondencias. Para la huella del cierre, conservar el orden de cada arreglo. La política fija el orden de ingestión del manifiesto del caso y de las filas. Una vez emitido un ID, vincular evidencia o confirmar una segunda procedencia no lo cambia en esa ejecución. Repetir el mismo manifiesto reproduce IDs, orden de salida y explicaciones. Los IDs provisionales entre sesiones con distintos manifiestos requieren un registro de correspondencias en la futura persistencia. El piloto no promete reconstruir un vínculo que la fuente perdió.

### Controles de salida

- Mostrar número de movimientos resueltos, cantidad de nuevas observaciones en revisión, motivos de omisión e incidencias. Mostrar importes separados para identidad resuelta y en revisión, sin sumarlos como si representaran el mismo conjunto confirmado. Conservar la moneda de cada incidencia.
- Para los movimientos de identidad resuelta, el total de control suma las partidas con categoría, sin categoría y con clasificación en revisión una sola vez. El mayor y sus vínculos generan conteos propios. Si se muestra un asiento anulado, se rotula como evidencia contable.
- Incorporar evidencia del mayor posterior agrega procedencia y vínculos, conserva los campos originales y no modifica la categoría confirmada del fixture. Repetir la incorporación es idempotente.
- En una futura implementación con almacenamiento, auditar cambios de identidad y clasificación, versionar las reglas y verificar permisos por empresa, membresía y cuenta con pruebas de dos empresas. El piloto solo afirma aislamiento del contexto sintético.
