# Roadmap de TESORIQ PRO

La secuencia está aprobada. Las funcionalidades nuevas siguen sujetas a la aprobación de Angie para cada etapa. Los requisitos de aceptación se detallan en [REQUERIMIENTOS.md](REQUERIMIENTOS.md).

| Etapa aprobada | Estado actual | Condición de salida |
| --- | --- | --- |
| 1. Estabilización de la aplicación actual | En validación. Hay evidencia parcial de acceso, interfaz y consulta de un consolidado en la app desplegada. | Completar EST-01 a EST-04 con evidencia de persistencia tras reinicio, aislamiento, regresión y recuperación. |
| 2. Banking Intelligence y clasificación de movimientos | Alcance funcional BI-001 a BI-014 aprobado. Política de identidad, perfil CSV inicial y taxonomía con reglas de evidencia aprobados en BI-02. Piloto Python local completado en [BI-03](BI_V01_PILOT_REPORT.md). | Validar primero el piloto de solo lectura. Después habilitar repositorio, enriquecimiento, maestros e intervención manual cuando se aprueben sus dependencias técnicas. |
| 3. TESORIQ Cash Flow | Propuesto en alcance funcional. | Partir de movimientos bancarios deduplicados. Validar saldos, traspasos internos, moneda y visibilidad de partidas sin clasificar en los totales y el detalle. |
| 4. TESORIQ Treasury | Pendiente. | Definir cuentas propias y empresas, origen del saldo de corte y consolidación por moneda. |
| 5. TESORIQ Forecast | Pendiente. | Disponer de históricos confiables, saldos y supuestos explícitos para comparar proyecciones con resultados. |
| 6. TESORIQ Intelligence | Pendiente. | Definir métricas y alertas explicables, validarlas con responsables financieros y aprobar el uso de servicios externos cuando corresponda. |

La optimización de 50.000 a 200.000 movimientos queda suspendida. El banco de pruebas versionado sirve para escenarios sintéticos acotados y no acredita esos volúmenes.

## Secuencia de Banking Intelligence

1. Completar la aceptación de EST-01 a EST-03 según la secuencia aprobada. Registrar el estado de recuperación de EST-04 y su evidencia por separado. [Estado de estabilización](PRUEBAS.md#revisión-bi-02--29-de-noviembre-de-2026)
2. **Completado.** Angie aprobó la identidad y deduplicación, el perfil CSV inicial y la taxonomía con sus reglas de evidencia del [diseño BI-02](BI_V01_TECHNICAL_DESIGN.md). [Registro de aprobación](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026).
3. **Completado en local.** Angie autorizó por separado implementar y probar BI-03 en una cuenta sintética VES, con tres modalidades y clasificación de solo lectura. Pasaron T01–T24. BI-04 añade un [laboratorio Streamlit local independiente](BI_V01_LAB.md). La aceptación de estabilización sigue el paso 1 y la incorporación productiva exige autorización posterior. [Informe del motor](BI_V01_PILOT_REPORT.md)
4. **BI-05A y BI-05B verificados en local.** La candidata integra el historial en la ruta de la aplicación para cierres sintéticos autorizados. La validación y activación en nube requieren autorización de publicación. [Alcance y resultados](BI_V01_HISTORIAL.md)
5. Diseñar el repositorio durable para las tres modalidades. Antes de escribir o usar datos de clientes, aprobar identidad persistente, permisos por empresa, recuperación y trazabilidad.
6. Incorporar enriquecimiento posterior, maestro de contrapartes y homologación por empresa. Con confirmaciones trazables, habilitar clasificación individual y masiva y reutilización de patrones privados.
7. Conectar Cash Flow cuando estén resueltos los recuentos de movimientos, las partidas sin clasificar, los traspasos y las condiciones de saldos y moneda.

Esta secuencia propone un orden técnico dentro de las etapas aprobadas. El detalle permanece en el [backlog](BACKLOG.md) y en [los criterios de aceptación](REQUERIMIENTOS.md#banking-intelligence).
