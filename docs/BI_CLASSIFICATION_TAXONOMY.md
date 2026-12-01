# Taxonomía de clasificación financiera · V0.1

**BI-02 · Taxonomía y reglas de evidencia aprobadas.** [Registro de aprobación](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026). El catálogo inicial usa cuatro niveles, en este orden: **naturaleza → actividad → categoría → subcategoría**. El código completo identifica una ruta estable dentro de la versión. La naturaleza refleja el sentido en la cuenta según el importe bancario: `ENT` para entrada y `SAL` para salida. Una partida elegible siempre mantiene ese sentido, incluso cuando la categoría queda sin determinar. Las filas de importe cero o inválido se informan como incidencias u omisiones de entrada.

Los ejemplos son sintéticos. El catálogo describe el piloto de clasificación. El criterio de presentación de un futuro módulo Cash Flow se decidirá en su propia etapa.

## Catálogo aprobado para el piloto

| Código | Naturaleza | Actividad | Categoría | Subcategoría |
| --- | --- | --- | --- | --- |
| ENT.OPE.COB.CLI | Entrada | Operación | Cobros | Cobranza a clientes |
| SAL.OPE.PAG.PRO | Salida | Operación | Pagos operativos | Proveedores |
| SAL.OPE.PER.NOM | Salida | Operación | Personal | Nómina |
| SAL.OPE.TRI.FIS | Salida | Operación | Tributos y aportes | Impuestos fiscales |
| SAL.OPE.TRI.PAR | Salida | Operación | Tributos y aportes | Aportes parafiscales |
| SAL.OPE.GSB.COM | Salida | Operación | Gastos bancarios | Comisiones y servicios bancarios |
| SAL.INV.ACT.CPA | Salida | Inversión | Activos e inversiones | Adquisición de activos |
| ENT.INV.ACT.VTA | Entrada | Inversión | Activos e inversiones | Venta de activos |
| ENT.FIN.DEU.DES | Entrada | Financiamiento | Deuda | Desembolso de préstamo |
| SAL.FIN.DEU.CAP | Salida | Financiamiento | Deuda | Pago de capital |
| SAL.FIN.GFI.INT | Salida | Financiamiento | Gastos financieros | Intereses de deuda |
| SAL.FIN.GFI.COM | Salida | Financiamiento | Gastos financieros | Comisión de financiamiento |
| ENT.ESP.REN.INT | Entrada | Especiales | Rendimientos bancarios | Abono de intereses bancarios |
| ENT.INT.TRA.REC | Entrada | Movimientos internos | Traspaso propio | Recibido |
| SAL.INT.TRA.ENV | Salida | Movimientos internos | Traspaso propio | Enviado |
| ENT.ESP.AJU.REV | Entrada | Especiales | Ajustes bancarios | Reverso de una salida |
| SAL.ESP.AJU.REV | Salida | Especiales | Ajustes bancarios | Reverso de una entrada |
| ENT.ESP.AJU.REI | Entrada | Especiales | Ajustes bancarios | Devolución o reintegro |
| ENT.SCL.SCL.SCL | Entrada | Sin clasificar | Sin clasificar | Evidencia insuficiente o por revisar |
| SAL.SCL.SCL.SCL | Salida | Sin clasificar | Sin clasificar | Evidencia insuficiente o por revisar |

Las dos rutas `SCL` son agrupaciones de lectura. `categoria_sugerida_id` queda nulo cuando falta evidencia o existe conflicto. Si hay una confirmación previa de fixture, se muestra aparte y la alerta señala los cambios de evidencia. Las incidencias de identidad quedan en su sección de revisión y fuera del total de movimientos resueltos. Un asiento anulado del mayor conserva su estado como evidencia contable.

## Reglas locales y evidencia mínima

Cada regla valida el sentido bancario y aplica patrones específicos a campos autorizados. La normalización de texto permite diferencias esperadas de tildes, mayúsculas y espacios. Se conserva la cadena original, y términos genéricos como «pago», «transferencia», el nombre de un banco o «comisión» aislado quedan por debajo del umbral de sugerencia. Los códigos de cuentas de ejemplo pertenecen al fixture y no determinan un plan contable general.

| Regla | Cuándo se activa | Propuesta y confianza inicial |
| --- | --- | --- |
| R-TRP | La cuenta contraparte figura como propia en el maestro sintético del propietario y una referencia o comprobante explícito vincula el movimiento con esa cuenta. | Traspaso interno según signo. Alta. Una sola cuenta está dentro del piloto. Se conserva una partida y la contraparte queda como evidencia de un destino externo al universo leído. |
| R-REV | Una referencia de reverso identifica un movimiento previo único, misma cuenta y moneda, con importe exacto de signo opuesto. | Reverso del signo correspondiente. Alta. Ambas filas bancarias permanecen visibles y el vínculo explica la relación. |
| R-REI | La descripción bancaria explicita una devolución o reintegro acreditado. Carece de relación probada de reverso. | Reintegro. Media. Si solo consta «reverso» sin referencia inequívoca, se abre revisión. |
| R-CTB | Existe vínculo contable verificado, la contrapartida está homologada en el fixture y la categoría concuerda con el signo. | Categoría homologada. Alta para el vínculo y homologación verificables. Si dos contrapartidas elegibles apuntan a rutas incompatibles y falta atribución explícita, revisión. |
| R-COB / R-PRO | Texto bancario específico, como «cobranza factura cliente» o «pago factura proveedor», con sentido compatible. | Cobranza o proveedores. Media con solo la evidencia bancaria específica. |
| R-NOM | Texto explícito de una corrida de nómina o referencia de nómina reconocida por el perfil. | Nómina. Media con una señal bancaria específica. |
| R-IMP / R-PAR | Texto bancario específico como «pago IVA» o «aporte parafiscal». | Impuestos fiscales o aportes parafiscales. Media con una señal bancaria específica. |
| R-COM | Tarifa bancaria explícita por servicio, mantenimiento, transferencia o cuenta. | Comisiones y servicios bancarios. Media con una señal bancaria específica. La palabra «transferencia» dentro de una tarifa no convierte el cargo en traspaso. |
| R-GFI | Cargo explícito por intereses de deuda o comisión asociada a un préstamo identificado. | Gastos financieros, intereses o comisión. Media con una señal bancaria específica. |
| R-REN | Abono bancario explícito de intereses. | Rendimientos bancarios. Media con una señal bancaria específica. |
| R-INV / R-DEU | Texto explícito de compra o venta de un activo, desembolso o pago de capital de un préstamo identificado, o contrapartida verificada mediante R-CTB. | Inversión o deuda según texto y signo. Media por texto específico y alta por vínculo contable verificable. |
| R-NULA | La evidencia es genérica, débil o inexistente. | Sin clasificar, sin sugerencia. Mostrar las señales débiles si existen. |

## Precedencia y contradicciones

1. **Integridad.** Se verifica alcance, identidad y validez del registro. Una fila inválida se trata como incidencia de entrada y un posible duplicado pasa a revisión de identidad. Las dos situaciones preceden a la clasificación.
2. **Vínculos y señales elegibles.** Las relaciones específicas de reverso o traspaso con evidencia se evalúan primero. Después se evalúan contrapartidas homologadas mediante vínculos verificados y señales bancarias explícitas. Cuando varias reglas coinciden en la misma ruta, se informa la evidencia más fuerte y se conservan las demás como respaldo.
3. **Contradicciones antes de elegir.** Si dos señales elegibles se contradicen sobre categoría, titularidad o signo, prevalece la revisión sobre la prioridad de una regla. Cuando el mismo vínculo tiene referencia fiable pero discrepa en moneda, monto o roles, se registra la diferencia y las dos fuentes. Una referencia contable candidata que carece de confirmación no invalida por sí sola una señal bancaria elegible. Una etiqueta genérica es evidencia insuficiente, no una categoría en conflicto.
4. **Confirmación previa.** Se presenta la categoría confirmada que ya traiga el fixture. Si una regla o una evidencia posterior indica otra ruta, se muestra la discrepancia, y el valor confirmado permanece hasta una futura revisión explícita. Una confirmación previa no presta autoridad a otros movimientos de la muestra.
5. **Empates.** Si quedan dos rutas elegibles incompatibles se devuelve `requiere_revision`. Si varias reglas compatibles sugieren la misma ruta, se escoge la de mayor confianza y, a igualdad, se usa un orden versionado de reglas para presentar una explicación estable. El resultado nunca depende del orden de un diccionario.

| Confianza | Condición | Salida normal |
| --- | --- | --- |
| Alta | Vínculo verificado con homologación válida, original de reverso identificado o titularidad propia sustentada. | Sugerencia con fuente, evidencia concreta y regla. |
| Media | Una regla bancaria específica, compatible con importe y signo. | Sugerencia explicable. |
| Baja | Solo indicios genéricos, ambiguos o incompatibles. | Sin clasificar o revisión. La confianza baja no produce una sugerencia promocionada. |
| Sin evidencia | Campos informativos ausentes y ningún indicio evaluable. | Sin clasificar. |

La clasificación del piloto genera categorías en memoria. BI-009 a BI-012 mantienen como alcance aprobado el maestro privado por empresa, la homologación personalizable, los patrones históricos confirmados y la clasificación manual individual o masiva. La V0.1 solo representa los maestros y homologaciones como fixtures de lectura. Su edición, persistencia, uso entre usuarios y reutilización de patrones corresponden a futuras autorizaciones independientes.

El vocabulario de estado y evidencia sigue el [contrato](BI_MOVEMENT_CONTRACT.md). Los resultados esperados y casos límite están en [BI_TEST_CASES.md](BI_TEST_CASES.md).
