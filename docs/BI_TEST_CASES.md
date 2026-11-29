# Casos sintéticos de aceptación · Banking Intelligence V0.1

**BI-02 · Especificación de aceptación.** El [perfil CSV inicial está aprobado](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026). Los casos BI están descritos con resultados esperados. La ejecución de BI-03 está documentada en el [informe del piloto](BI_V01_PILOT_REPORT.md#resultados-individuales). Cada caso se aísla en memoria y usa una sola cuenta bancaria ficticia en VES, con propietario `PERSONA-SIM-A`, empresa nula y cuenta `CTA-SIM-01`. Una prueba negativa presenta un cierre de `PERSONA-SIM-B` al mismo contexto.

[Diseño técnico](BI_V01_TECHNICAL_DESIGN.md) · [Contrato](BI_MOVEMENT_CONTRACT.md) · [Taxonomía](BI_CLASSIFICATION_TAXONOMY.md)

## Datos de prueba

**Extracto B** · CSV UTF-8, fechas ISO, coma como delimitador, punto decimal, importe firmado y referencia como texto. `IdBanco` es confiable y único según el perfil del fixture. `Contraparte`, `Comprobante` y `ReversaDe` son evidencias opcionales preservadas en la fila de origen. El manifiesto del caso aporta una única cuenta contraparte propia conocida `CTA-SIM-AUX`, del mismo propietario. El comprobante aparece en el extracto y el perfil lo vincula a esa contraparte. La otra cuenta queda fuera de los movimientos del piloto.

```csv
IdBanco,Fecha,Moneda,Importe,Descripcion,Referencia,Contraparte,Comprobante,ReversaDe
BN-001,2026-01-08,VES,1000.00,Transferencia,0007,,,
BN-002,2026-01-09,VES,-15.00,Comisión mantenimiento cuenta,0008,,,
BN-003,2026-01-10,VES,-200.00,Pago IVA período ficticio,0009,,,
BN-004,2026-01-11,VES,-500.00,Pago nómina quincena 01,0010,,,
BN-005,2026-01-11,VES,-300.00,Traspaso propio,0011,CTA-SIM-AUX,TRP-05,
BN-006,2026-01-12,VES,-100.00,Transferencia,0012,,,
BN-007,2026-01-12,VES,-100.00,Transferencia,0012,,,
BN-008,2026-01-13,VES,-70.00,Pago nómina lote 07,0013,,,
BN-009,2026-01-14,VES,15.00,Reverso comisión,0014,,,BN-002
BN-010,2026-01-14,VES,800.00,Desembolso préstamo P-SIM-9,0015,,,
BN-011,2026-01-15,VES,-240.00,Compra de activo equipo ficticio,0016,,,
BN-012,2026-01-15,VES,-12.00,Comisión de financiamiento préstamo P-SIM-9,0017,,,
```

**Mayor M** · CSV independiente. El importe en la fila `banco_contable` obedece el mismo convenio de signo que el extracto para este perfil. El importe de la contrapartida describe esa línea del asiento y se conserva como evidencia. La equivalencia contable local indica que `CXC-SIM` corresponde a `ENT.OPE.COB.CLI` e `IVA-SIM` a `SAL.OPE.TRI.FIS`. `CXC-SIM` aparece en un asiento sin banco correspondiente para comprobar que el mayor no genera efectivo.

```csv
Asiento,Linea,Fecha,Moneda,Importe,Rol,CuentaContable,RefBanco,Anulado
AS-001,01,2026-01-08,VES,1000.00,banco_contable,BANCO-SIM,0007,no
AS-001,02,2026-01-08,VES,-1000.00,contrapartida,CXC-SIM,0007,no
AS-008,01,2026-01-13,VES,-70.00,banco_contable,BANCO-SIM,0013,no
AS-008,02,2026-01-13,VES,70.00,contrapartida,IVA-SIM,0013,no
AS-999,01,2026-01-17,VES,42.00,banco_contable,BANCO-SIM,9999,no
AS-999,02,2026-01-17,VES,-42.00,contrapartida,CXC-SIM,9999,no
```

**Cierre C** · Fixture histórico sin archivo original, de `PERSONA-SIM-A`, cierre `CIERRE-SIM-01` asociado explícitamente a `CTA-SIM-01`. Construir `movs_banco_raw` con las siete claves serializadas vigentes. Los cuatro miembros son BN-001, BN-002, BN-006 y BN-007, en ese orden, conservando campos normalizados y usando `B-00001` a `B-00004` como IDs legados. Agregar `movs_libros_raw` con un registro normalizado de banco contable equivalente a la primera línea de AS-001 y usar `origen: "libros"`. El perfil del fixture atribuye esa fila a banco contable y conserva su signo para verificar el vínculo. El cierre trae una marca editable `Conciliado (C1)` en `consolidado_rows` y carece de vínculos explícitos y de códigos contables. En los resultados se distingue el vínculo de referencia que BI puede verificar mediante los dos registros de aquel contexto contable que se perdió en el JSON. La marca editable no acredita por sí sola el estado del movimiento.

## Oráculo por modalidad

| Modalidad y entrada | Efectivo esperado | Resultado de la clasificación |
| --- | --- | --- |
| M1 · Solo cierre C | 4 movimientos, total firmado **785,00 VES**. 4 originales históricos normalizados y 1 observación contable. | BN-002 comisión operativa media. BN-001, BN-006 y BN-007 sin clasificar. Estado de conciliación `desconocido` en ausencia de un vínculo de conciliación explícito y atribuible. Se verifica un vínculo de referencia con la línea bancaria del mayor. La homologación queda pendiente por falta de código y rol de contrapartida. |
| M2 · Extracto B y mayor M | 12 movimientos, entradas **1.815,00**, salidas **−1.537,00**, total firmado **278,00 VES**. 6 observaciones de mayor, 2 vínculos contables verificables y 1 asiento de mayor sin efectivo relacionado. | 9 sugeridos, 2 sin clasificar, 1 en revisión de clasificación. AS-001 explica BN-001 como cobranza alta. AS-008 y la señal de nómina de BN-008 producen un conflicto. |
| M3 · Solo extracto B | 12 movimientos, mismas entradas, salidas y total firmado que M2. | 9 sugeridos, 3 sin clasificar y 0 en revisión. BN-001 conserva su importe y queda visible sin categoría. BN-008 sugiere nómina media ante la única señal bancaria específica. |

| Movimiento | Esperado M3 | Diferencia M2 |
| --- | --- | --- |
| BN-001 | Sin clasificar, baja | ENT.OPE.COB.CLI, alta, R-CTB, vínculo AS-001. |
| BN-002 | SAL.OPE.GSB.COM, media, R-COM | Igual. |
| BN-003 | SAL.OPE.TRI.FIS, media, R-IMP | Igual. |
| BN-004 | SAL.OPE.PER.NOM, media, R-NOM | Igual. |
| BN-005 | SAL.INT.TRA.ENV, alta, R-TRP | Igual. Cuenta propia respaldada por contraparte y comprobante. |
| BN-006 | Sin clasificar, baja | Igual. Identidad separada de BN-007. |
| BN-007 | Sin clasificar, baja | Igual. Identidad separada de BN-006. |
| BN-008 | SAL.OPE.PER.NOM, media, R-NOM | Requiere revisión, sin propuesta activa, confianza baja. Mostrar R-NOM y R-CTB con ambas fuentes. |
| BN-009 | ENT.ESP.AJU.REV, alta, R-REV | Igual. Referencia al original BN-002. Conservar BN-002 y BN-009. |
| BN-010 | ENT.FIN.DEU.DES, media, R-DEU | Igual. |
| BN-011 | SAL.INV.ACT.CPA, media, R-INV | Igual. |
| BN-012 | SAL.FIN.GFI.COM, media, R-GFI | Igual. |

El saldo de control de **278,00 VES** es una suma firmada de partidas sintéticas, no un cálculo de Cash Flow. M3 conserva 3 partidas sin clasificar por **800,00 VES netos**. M2 conserva 2 partidas sin clasificar por **−200,00 VES netos** y 1 en revisión por **−70,00 VES**. Los subtotales de clasificación suman el conjunto admitido por identidad.

## Pruebas de aceptación del motor

| Caso | Preparación o acción | Resultado esperado |
| --- | --- | --- |
| T01 · Reusar un cierre | Cargar C desde el contexto propietario válido. | Resultado M1. Cada fila guarda ID legado y posición de arreglo. Hoja y fila física ausentes. El objeto de cierre recibido permanece idéntico. |
| T02 · Cierre solo resumen | Quitar `movs_banco_raw` de C y conservar mayor, resumen y consolidado. Repetir con arreglo de banco vacío. | «Cierre sin detalle», resumen visible y 0 movimientos para clasificar. No reconstruir a partir de etiquetas, celdas ni montos `float` del consolidado. |
| T03 · Extracto y mayor | Cargar B y M por separado en una ejecución M2, sin cierre formal. | Resultado M2. La contrapartida de AS-999 queda sin vínculo. Los datos originales de B y sus signos se conservan. |
| T04 · Extracto solo | Cargar B mediante M3. Retirar luego descripción y referencia de un registro válido en una prueba aislada. | Resultado M3. El registro sin señales queda visible y con confianza `sin_evidencia`. Su importe permanece en los totales resueltos. |
| T05 · Enriquecimiento | Cargar B sin M. Agregar M posteriormente y repetir la carga de M. | M3 evoluciona a M2. Permanece el ID de BN-001 y todos sus campos originales. Hay 2 vínculos verificables al final de ambas cargas, sin duplicar movimientos ni vínculos. |
| T06 · Recarga y variación de mapeo | Cargar dos veces B con el mismo perfil, una con otro nombre de archivo. Luego enviar los mismos bytes con otro mapeo. | 12 identidades y 12 observaciones bancarias. El mapeo alternativo produce `mapeo_en_conflicto` y ningún cambio de conteos. |
| T07 · Misma identidad entre modalidades | Cargar C y después el archivo de una fila BN-001, con un enlace explícito de prueba a la primera observación de C. | Quedan 4 movimientos y el control sigue en 785,00 VES. BN-001 tiene dos procedencias, mismo ID y ningún cambio en el importe. |
| T08 · Coincidencia entre modalidades sin enlace | Repetir T07 sin la atribución explícita. | 4 movimientos resueltos y 1 observación de 1.000,00 VES en revisión. No fusionar por fecha, importe, descripción, referencia o ID legado, ni sumar esa observación al total resuelto. |
| T09 · Pagos indistinguibles legítimos | Cargar BN-006 y BN-007 en un archivo aislado. Repetir con ambos IDs vacíos y el resto de los campos idénticos. | 2 movimientos y total −200,00 VES en ambos escenarios. El primero distingue IDs confiables. El segundo distingue ocurrencias del lote. |
| T10 · Solape con ID confiable | Tras B, cargar otro archivo con BN-006 y mismo núcleo financiero. Agregar otra fila con ID BN-013 y las mismas fecha, moneda, referencia, descripción e importe. | BN-006 agrega procedencia. BN-013 conserva identidad propia. Resultado: 13 movimientos, 14 observaciones bancarias, 178,00 VES. |
| T11 · ID repetido o discrepante | Tras B, cargar un archivo con BN-006 por −101,00. En ejecución aparte cargar un archivo nuevo con dos filas del mismo ID BN-006. | En el primer caso, el original de −100,00 sigue resuelto y el nuevo dato queda en revisión. En el segundo, el perfil de unicidad falla para ese ID y ambas ocurrencias quedan en revisión, sin elegir un original arbitrario. |
| T12 · Candidatos múltiples | Tras B, cargar un archivo con una partida sin ID, por −100,00, fecha y ref. de BN-006 y BN-007. | Mostrar los 2 candidatos con sus fuentes. Los 12 movimientos existentes permanecen y −100,00 VES se muestra solo en el bloque de revisión de nuevas observaciones. |
| T13 · Traspaso propio | Usar BN-005 con y sin el maestro sintético o el comprobante. | Con los dos, ruta SAL.INT.TRA.ENV alta y 1 movimiento. Sin uno, «Sin clasificar». La contraparte aporta contexto y no añade una segunda fila financiera. |
| T14 · Comisiones, impuestos y nómina | Consultar BN-002, BN-003, BN-004 y BN-012 de B. Sustituir por texto genérico «comisión» en una prueba aislada. | Ruta y explicación exactas del oráculo. «Comisión» aislada queda sin clasificar. Repetir con «comisión transferencia» y esperar gasto bancario cuando el perfil identifica tarifa explícita. |
| T15 · Categorías contradictorias | Consultar BN-008 en M2. Separadamente, quitar la cuenta homologada de AS-008 y volver a evaluar. | Primer caso, revisión con señales de nómina e impuesto. Segundo, conserva la sugerencia bancaria de nómina porque la contrapartida ya no aporta una ruta elegible. |
| T16 · Campos en conflicto | Variar importe de AS-001 banco a 999,99 conservando una referencia única. Repetir en un caso con moneda discrepante. | El vínculo es contradictorio, con valores y referencias de las dos fuentes. BN-001 permanece en 1.000,00 VES y en revisión de clasificación. El mayor discrepante no añade un movimiento. |
| T17 · Categoría confirmada | Inyectar BN-008 con nómina confirmada en el fixture y agregar el mayor. | La confirmación previa sigue visible, la evaluación queda en revisión y muestra la discrepancia. No hay escritura ni recategorización efectiva. |
| T18 · Reverso sin original | Consultar BN-009 con BN-002 y luego quitar BN-002 del caso. | Con original, vínculo R-REV y las dos filas visibles. Sin original, BN-009 solo queda en revisión, con sus 15,00 VES conservados. |
| T19 · Anulación y grupos | Marcar AS-001 anulado en M. En caso separado, aportar un grupo explícito de dos líneas bancarias por 600,00 y 400,00 vinculadas al banco de 1.000,00 con roles declarados. | La anulación no crea efectivo ni habilita homologación. El grupo conserva los miembros y el importe no se duplica. Solo clasificar el movimiento si el manifiesto acredita una categoría única atribuible. |
| T20 · Entradas de distinta calidad | Incorporar `0.00`, `1.001`, USD, fecha inválida, fila con «Saldo inicial» y una referencia `0007` en una fila válida. | Cero y saldo se reportan como omisiones. Precisión, moneda y fecha incompatibles se reportan como incidencias. La fila válida conserva los ceros iniciales. |
| T21 · Alcance | Presentar C con propietario B, cambiar el alcance de una evidencia del mayor y volver a probar con la cuenta de banco incorrecta. | Ninguna partida ajena se incorpora o se devuelve. Diagnóstico por alcance y controles separados por cuenta. |
| T22 · Reproducción y regresión | Repetir manifiestos con igual orden y perfil. Hacer fallar invocaciones a clientes de red o escritura y ejecutar pruebas de conciliación existentes. | Mismos IDs locales, importes, categorías, evidencias y orden. Cero consultas externas, cero escrituras y la regresión C1–C4 continúa verde. |
| T23 · Histórico actualizado | Cambiar solo la etiqueta y marcas del consolidado de C. Luego cambiar la lista fuente en un caso aparte. | El cambio editorial conserva los cuatro IDs y la procedencia. El cambio de lista crea una observación de snapshot distinta y aplica la política de candidatos. |
| T24 · Estados independientes | Cargar una copia de C con un vínculo de conciliación explícito para BN-001 en el fixture. Procesar también BN-002 desde el cierre con estado pendiente explícito. | BN-001 queda conciliado y sin clasificar. BN-002 conserva la sugerencia de comisión y el estado pendiente. Cambiar la categoría sugerida no altera el estado de conciliación. |

Para automatizar, registrar por caso la versión de los perfiles y del catálogo, el manifiesto de entrada, los importes decimales exactos, los IDs y precedencias esperadas y los códigos de incidencias. Las pruebas compararán el informe como salida de solo lectura. Las expectativas que dependen de la app desplegada pertenecen a [EST-01 a EST-04](PRUEBAS.md#revisión-bi-02--29-de-noviembre-de-2026).
