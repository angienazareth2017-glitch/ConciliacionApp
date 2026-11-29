# Roadmap de TESORIQ PRO

La secuencia está aprobada. Las funcionalidades nuevas siguen sujetas a la aprobación de Angie para cada etapa. Los requisitos de aceptación se detallan en [REQUERIMIENTOS.md](REQUERIMIENTOS.md).

| Etapa aprobada | Estado actual | Condición de salida |
| --- | --- | --- |
| 1. Estabilización de la aplicación actual | En validación. PostgreSQL y el ajuste visual existen en la rama de pruebas. | Acreditar reinicio con cuenta y cierre persistentes en la nube, aislamiento entre dos cuentas y una prueba de regresión de importación, conciliación y exportación. |
| 2. Banking Intelligence y clasificación de movimientos | Alcance funcional BI-001 a BI-014 aprobado. Implementación pendiente. | Validar primero el piloto de solo lectura. Después habilitar repositorio, enriquecimiento, maestros e intervención manual cuando se aprueben sus dependencias técnicas. |
| 3. TESORIQ Cash Flow | Propuesto en alcance funcional. | Partir de movimientos bancarios deduplicados. Validar saldos, traspasos internos, moneda y visibilidad de partidas sin clasificar en los totales y el detalle. |
| 4. TESORIQ Treasury | Pendiente. | Definir cuentas propias y empresas, origen del saldo de corte y consolidación por moneda. |
| 5. TESORIQ Forecast | Pendiente. | Disponer de históricos confiables, saldos y supuestos explícitos para comparar proyecciones con resultados. |
| 6. TESORIQ Intelligence | Pendiente. | Definir métricas y alertas explicables, validarlas con responsables financieros y aprobar el uso de servicios externos cuando corresponda. |

La optimización de 50.000 a 200.000 movimientos queda suspendida. El banco de pruebas versionado sirve para escenarios sintéticos acotados y no acredita esos volúmenes.

## Secuencia de Banking Intelligence

1. Completar la aceptación de EST-01, EST-02 y EST-03 en Streamlit Cloud y definir taxonomía, contrato de movimientos y pruebas sintéticas.
2. Tras la autorización técnica, evaluar el piloto con **una cuenta bancaria en VES, datos sintéticos y clasificación de solo lectura**. Usar reglas deterministas locales y evidencia cualitativa.
3. Diseñar el repositorio central, identidad, procedencia y deduplicación para las [tres modalidades aprobadas](BANKING_INTELLIGENCE.md#tres-modalidades-aprobadas). Antes de escribir datos o trabajar con empresas, aprobar el diseño de persistencia y verificar autorización y trazabilidad.
4. Incorporar enriquecimiento posterior, maestro de contrapartes y homologación por empresa. A partir de confirmaciones trazables, habilitar clasificación individual y masiva y reutilización de patrones privados.
5. Conectar Cash Flow cuando estén resueltos los recuentos de movimientos, las partidas sin clasificar, los traspasos y las condiciones de saldos y moneda.

Esta secuencia propone un orden técnico dentro de las etapas aprobadas. El detalle permanece en el [backlog](BACKLOG.md) y en [los criterios de aceptación](REQUERIMIENTOS.md#banking-intelligence).
