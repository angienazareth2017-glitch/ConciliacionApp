# Banking Intelligence V0.1 · Informe del piloto BI-03

**29 de noviembre de 2026.** Piloto local de solo lectura en `tesoriq/banking-intelligence-v01`. Diseño de referencia [`638fc05`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/638fc05fb72cc27f6e786d6360240327e53140a1) y registro de aprobación técnica [`8be02ac`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/8be02acb6b58d0d9709babc8429dfe035bc95661). Las ejecuciones usaron una cuenta ficticia en VES. El motor usa la biblioteca estándar de Python y mantiene los resultados durante la ejecución.

## Cómo reproducir

Clona o descarga la rama del piloto. Desde la carpeta que contiene `banking_intelligence/`, ejecuta los siguientes comandos. La primera línea presenta un resumen y las tres siguientes muestran el detalle JSON de cada modalidad.

```text
python -m banking_intelligence --modalidad M2
python -m banking_intelligence --modalidad M1 --json
python -m banking_intelligence --modalidad M2 --json
python -m banking_intelligence --modalidad M3 --json
```

- **M1** lee el [cierre sintético](../tests/fixtures/bi_v01/cierre.json). Su perfil atribuye explícitamente la línea sintética del mayor a banco contable.
- **M2** lee el [extracto](../tests/fixtures/bi_v01/extracto.csv) y el [mayor](../tests/fixtures/bi_v01/mayor.csv), sin generar un cierre formal.
- **M3** lee el mismo extracto. El [perfil sintético](../tests/fixtures/bi_v01/perfil.json) declara homologaciones y la evidencia permitida de cuenta propia.

La salida JSON incluye los lotes y sus huellas, las observaciones con sus campos originales y localizadores, los movimientos resueltos, las observaciones en revisión de identidad, las líneas del mayor, vínculos, incidencias y clasificación por movimiento. Los importes se escriben como cadenas decimales con signo. Cada sugerencia detalla regla y versión, ruta del catálogo, fuente, evidencia y confianza. Los registros de confirmación previos provienen del escenario suministrado y se muestran separados de la evaluación. El informe excluye los bytes de entrada del JSON. Los archivos aceptados permanecen disponibles en los lotes en memoria.

## Comparación con el oráculo BI-02

Cada valor aparece como **esperado / observado**. Las salidas mantienen signo negativo. La diferencia de importes y conteos es cero en las tres modalidades.

| Modo | Movimientos | Entradas VES | Salidas VES | Total firmado VES | Sugeridos | Sin clasificar | En revisión de clasificación |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 4 / 4 | 1.000,00 / 1.000,00 | −215,00 / −215,00 | 785,00 / 785,00 | 1 / 1 | 3 / 3 | 0 / 0 |
| M2 | 12 / 12 | 1.815,00 / 1.815,00 | −1.537,00 / −1.537,00 | 278,00 / 278,00 | 9 / 9 | 2 / 2 | 1 / 1 |
| M3 | 12 / 12 | 1.815,00 / 1.815,00 | −1.537,00 / −1.537,00 | 278,00 / 278,00 | 9 / 9 | 3 / 3 | 0 / 0 |

| Modo | Importe sugerido VES | Importe sin clasificar VES | Importe en revisión de clasificación VES | Evidencia del mayor |
| --- | ---: | ---: | ---: | --- |
| M1 | −15,00 | 800,00 | 0,00 | Una observación y un vínculo verificado, sin homologación. |
| M2 | 548,00 | −200,00 | −70,00 | Seis observaciones, dos vínculos verificados y un asiento sin vínculo. |
| M3 | −522,00 | 800,00 | 0,00 | Sin mayor. |

La revisión de **identidad** tiene un control separado. En T08 quedan 4 movimientos resueltos por 785,00 VES y una observación de 1.000,00 VES en revisión. En T12 quedan 12 movimientos resueltos por 278,00 VES y otra observación por −100,00 VES en revisión. Los dos candidatos de T12 siguen consultables. El importe de una observación en duda queda fuera del control de identidades resueltas.

| Caso del extracto | Con banco solo | Con banco y mayor |
| --- | --- | --- |
| BN-001 · 1.000,00 VES | «Transferencia» queda sin clasificar. | La referencia `0007` y la contrapartida del asiento AS-001 sustentan «Cobranza a clientes», confianza alta. |
| BN-002 · −15,00 VES | «Comisiones y servicios bancarios», confianza media. | Se conserva la sugerencia bancaria. |
| BN-008 · −70,00 VES | «Nómina», confianza media. | El asiento AS-008 indica impuestos fiscales. Se muestran ambas fuentes y se deja el movimiento en revisión. |
| BN-009 · 15,00 VES | «Reverso de una salida», confianza alta. | Los movimientos original y reverso siguen disponibles y vinculados. |
| BN-012 · −12,00 VES | «Comisión de financiamiento», confianza media. | Se conserva la sugerencia bancaria y su justificación. |

## Resultados individuales

| Caso | Resultado | Control observado |
| --- | --- | --- |
| T01 | Pasó | Reutiliza 4 filas históricas, conserva orden e ID legado, y refleja procedencia incompleta. |
| T02 | Pasó | Un cierre sin banco o con lista vacía conserva el resumen y aporta 0 movimientos. |
| T03 | Pasó | M2 coincide con el oráculo. El mayor por sí solo aporta 0 movimientos bancarios. |
| T04 | Pasó | M3 coincide con el oráculo. Quitar descripción y referencia deja la partida visible y sin evidencia. |
| T05 | Pasó | Añadir y recargar el mayor conserva la identidad y los originales, con 2 vínculos al final. |
| T06 | Pasó | Una recarga renombrada conserva 12 observaciones. El mapeo distinto genera una incidencia. |
| T07 | Pasó | La correspondencia explícita une las dos procedencias de BN-001 y conserva el control de 785,00 VES. |
| T08 | Pasó | El posible duplicado queda visible en revisión por 1.000,00 VES. |
| T09 | Pasó | Dos partidas iguales permanecen separadas, con o sin ID nativo en el mismo lote. |
| T10 | Pasó | El solapamiento conserva 13 movimientos a partir de 14 observaciones y suma 178,00 VES. |
| T11 | Pasó | El ID discrepante se revisa conservando el original. Dos ocurrencias del mismo ID nuevo se aíslan. |
| T12 | Pasó | Se muestran dos candidatos y se separa el importe en revisión. |
| T13 | Pasó | El traspaso propio requiere la titularidad y el comprobante explícitos. |
| T14 | Pasó | Se distinguen tarifa bancaria, impuesto, nómina y comisión financiera. Una comisión genérica sigue sin clasificar. |
| T15 | Pasó | Las dos evidencias de BN-008 quedan visibles. Si se retira la homologación conflictiva, la señal de nómina vuelve a ser elegible. |
| T16 | Pasó | Diferencias de importe, moneda o sentido dejan incidencias. Se conserva el importe del banco. |
| T17 | Pasó | Mantiene la categoría confirmada del fixture y muestra la contradicción. |
| T18 | Pasó | Valida el reverso con original previo. En su ausencia conserva el importe y abre revisión. |
| T19 | Pasó | Excluye el asiento anulado de la homologación. Los grupos requieren atribución explícita para clasificar. |
| T20 | Pasó | Informa omisiones, precisión, moneda, fecha y CSV inválidos. Conserva la referencia `0007`. |
| T21 | Pasó | El rechazo por propietario o cuenta impide incorporar observaciones, lotes o evidencia ajena. |
| T22 | Pasó | Repite los mismos resultados con acceso a archivos y creación de conexiones bloqueados durante la ejecución en memoria. |
| T23 | Pasó | La edición de una etiqueta o marca conserva el lote. El cambio del detalle activa la política de candidatos. |
| T24 | Pasó | Conciliado y sin clasificar pueden coexistir. Una sugerencia de comisión convive con el estado pendiente. |

**Regresión local.** Con Python 3.12.14, Streamlit 1.67.0 y Pandas 3.1.1 pasaron 33 pruebas. Son 24 de BI, 4 de C1–C4 y 5 ya existentes de la aplicación. La regresión de la aplicación usó datos sintéticos y SQLite en memoria como doble de pruebas. Se verificó que los archivos de la aplicación, seguridad, esquema, dependencias y motor C1–C4 coinciden con la base. Se comparó además el JSON de las tres modalidades en procesos con distintas semillas de hash de Python. Los tres pares fueron idénticos byte por byte.

```text
python -m unittest discover -s tests -p "test_banking_intelligence.py" -v
python -m unittest discover -s tests -p "test_conciliacion_regresion.py" -v
python -m unittest discover -s tests -v
```

Para la última línea, usa el entorno de dependencias descrito en [PRUEBAS.md](PRUEBAS.md). Las primeras dos suites se ejecutan con la biblioteca estándar desde la raíz del repositorio.

## Decisiones de implementación, límites y riesgos

- El adaptador `csv_local.py` centraliza las dos entradas CSV y ofrece funciones independientes para banco y mayor. Esto evita divergencias de fecha, precisión y localizadores. El adaptador de cierre vive en `cierre.py`. El motor, la identidad, los vínculos y la taxonomía viven en módulos separados.
- El modo histórico acepta el esquema JSON del fixture con metadatos explícitos. Las marcas editables del consolidado se conservan como contexto del archivo, sin convertirlas en evidencia de enlace. La lectura de archivos reales, XLSX, variantes de SAP y cierres con datos fuera del contrato requiere validación posterior.
- Si un reverso y su supuesto original tienen la misma fecha y no hay evidencia temporal suficiente, se conservan y pasan a revisión. El piloto exige un original de fecha estrictamente anterior para verificarlo. Las referencias y los identificadores opacos se comparan como texto exacto. El enriquecimiento con una segunda fuente conserva el original primario.
- Los grupos de mayor con varias líneas bancarias requieren miembros explícitos. Las atribuciones incompatibles o los grupos superpuestos se registran para revisión. Un asiento con líneas anuladas no sustenta una sugerencia.
- Las reglas de comisiones, intereses y reversos describen el perfil del piloto. Su alcance financiero queda limitado a los ejemplos aprobados. Los totales son controles de lectura y la salida mantiene separados los estados de conciliación, evaluación y confirmación.
- La identidad local está acotada al manifiesto y al orden de ingestión. La recuperación entre sesiones, el almacenamiento durable, la resolución operativa de duplicados y la autorización por empresa requieren una etapa posterior. Los resultados de esta ejecución tampoco acreditan EST-01 a EST-04.
- La incorporación a Streamlit Cloud sigue sujeta a autorización. Este piloto se ejecuta desde la consola y el alcance de pruebas cubre exclusivamente datos sintéticos.
