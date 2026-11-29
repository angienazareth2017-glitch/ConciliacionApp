# Roadmap de TESORIQ PRO

La secuencia está aprobada. Las funcionalidades nuevas siguen sujetas a la aprobación de Angie para cada etapa. Los requisitos de aceptación se detallan en [REQUERIMIENTOS.md](REQUERIMIENTOS.md).

| Etapa aprobada | Estado actual | Condición de salida |
| --- | --- | --- |
| 1. Estabilización de la aplicación actual | En validación. PostgreSQL y el ajuste visual existen en la rama de pruebas. | Acreditar reinicio con cuenta y cierre persistentes en la nube, aislamiento entre dos cuentas y una prueba de regresión de importación, conciliación y exportación. |
| 2. Inteligencia bancaria y clasificación de movimientos | Pendiente. Existe clasificación heurística en el consolidado. | Aprobar el contrato de datos, categorías y permisos. Validar sugerencias explicables, revisión humana y tratamiento de duplicados y transferencias. |
| 3. TESORIQ Cash Flow | Propuesto en alcance funcional. | Validar entradas, salidas y flujo neto por período, cuenta y moneda, con desglose hasta el banco y tratamiento explícito de saldos y traspasos internos. |
| 4. TESORIQ Treasury | Pendiente. | Definir cuentas propias y empresas, origen del saldo de corte y consolidación por moneda. |
| 5. TESORIQ Forecast | Pendiente. | Disponer de históricos confiables, saldos y supuestos explícitos para comparar proyecciones con resultados. |
| 6. TESORIQ Intelligence | Pendiente. | Definir métricas y alertas explicables, validarlas con responsables financieros y aprobar el uso de servicios externos cuando corresponda. |

La optimización de 50.000 a 200.000 movimientos queda suspendida. El banco de pruebas versionado sirve para escenarios sintéticos acotados y no acredita esos volúmenes.

Si se autoriza un piloto de la etapa 2, el primer alcance es **una cuenta, una moneda y datos sintéticos**, con sugerencias de solo lectura sobre el historial. La clasificación persistente y el uso con empresas se revisan después de cumplir sus condiciones de datos y seguridad.
