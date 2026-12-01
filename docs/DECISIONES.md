# Decisiones de producto y arquitectura

| ID | Estado | Decisión |
| --- | --- | --- |
| D-01 | Aprobada | ChatGPT dirige estrategia y finanzas, Codex ejecuta el trabajo técnico autorizado y GitHub guarda cambios y evidencia. Angie aprueba decisiones e integración en `main`. |
| D-02 | Aprobada | La visión comercial se desarrolla en las seis etapas de [ROADMAP.md](ROADMAP.md). La optimización de 50.000 a 200.000 movimientos queda suspendida. Cualquier cambio al motor C1–C4 requiere autorización. |
| D-03 | Implementada en la rama de pruebas | Mantener la aplicación Streamlit y usar PostgreSQL externo en Supabase para cuentas e historial. El primer administrador se prepara en un proceso privado y el rol de servicio se configura fuera del código. La aceptación del despliegue se mantiene pendiente. |
| D-04 | Aplicada a este diagnóstico | Usar `dad62ec` como línea base porque contiene el trabajo de persistencia y el certificado. Comparar con `main` en `da354ae`. |
| D-05 | Alcance funcional aprobado, implementación pendiente | Limitar el piloto a una cuenta en VES, datos sintéticos y clasificación de solo lectura. Aplicar reglas deterministas, explicar cada sugerencia y conservar los cierres históricos. |
| D-06 | Diseño técnico por resolver | Las tres modalidades aprobadas alimentarán un repositorio central. Queda por definir su estructura y la transición desde el historial, así como identidad, deduplicación, procedencia y relaciones por empresa. |
| D-07 | Por resolver | Definir autorización por empresa y controles de datos, revisión de categorías, registro de cambios y recuperación. La conexión compartida del prototipo requiere una política comprobable antes del uso comercial. |
| D-08 | Propuesta para aprobación | Para Cash Flow histórico, usar banco como base de efectivo y mayor para contexto. Consolidar traspasos confirmados, documentar tasas, conservar montos originales y conciliar con saldos cuando estén disponibles. |
| D-09 | Por resolver para funciones posteriores | Establecer qué datos pueden enviarse a servicios externos, con qué autorización y cómo se registrarán. El piloto de Banking Intelligence usa reglas locales sin servicios externos de IA. |

## Banking Intelligence

Las decisiones BI-001 a BI-006 recogen el alcance previamente aprobado. BI-007 a BI-014 corresponden a la ampliación funcional de este encargo. En todos los casos la implementación está pendiente. El [alcance funcional](BANKING_INTELLIGENCE.md) documenta las tres modalidades y los principios de operación.

| ID | Estado | Decisión |
| --- | --- | --- |
| BI-001 | Aprobada funcionalmente · implementación pendiente | Usar un catálogo general de categorías financieras personalizable por empresa. |
| BI-002 | Aprobada funcionalmente · implementación pendiente | Sugerir categorías semiautomáticamente y permitir la revisión del usuario. |
| BI-003 | Aprobada funcionalmente · implementación pendiente | Tomar el extracto bancario como fuente del efectivo y el mayor de SAP como complemento contable. |
| BI-004 | Aprobada funcionalmente · implementación pendiente | Habilitar la clasificación independientemente de un cierre formal de conciliación. |
| BI-005 | Aprobada funcionalmente · implementación pendiente | Conservar la trazabilidad de movimientos, clasificaciones y cambios. |
| BI-006 | Aprobada funcionalmente · implementación pendiente | Permitir la carga independiente y opcional de extractos bancarios. |
| BI-007 | Aprobada funcionalmente · implementación pendiente | Permitir la carga opcional del mayor analítico dentro de Banking Intelligence. |
| BI-008 | Aprobada funcionalmente · implementación pendiente | Enriquecer posteriormente movimientos bancarios existentes con información contable, sin duplicarlos. |
| BI-009 | Aprobada funcionalmente · implementación pendiente | Incorporar un maestro de contrapartes financieras por empresa. |
| BI-010 | Aprobada funcionalmente · implementación pendiente | Incorporar una homologación personalizable entre cuentas contables y categorías financieras. |
| BI-011 | Aprobada funcionalmente · implementación pendiente | Reutilizar patrones de clasificaciones históricas confirmadas por los usuarios de la misma empresa. |
| BI-012 | Aprobada funcionalmente · implementación pendiente | Permitir clasificación manual individual y masiva. |
| BI-013 | Aprobada funcionalmente · implementación pendiente | Mostrar la fuente, la evidencia y el nivel de confianza de cada sugerencia. |
| BI-014 | Aprobada funcionalmente · implementación pendiente | Mantener los movimientos sin clasificar visibles en los análisis financieros. |

Cada decisión nueva debería registrar su responsable, alternativas consideradas, fecha y evidencia que motivó la aprobación. Los criterios comprobables se mantienen en [REQUERIMIENTOS.md](REQUERIMIENTOS.md) y [PRUEBAS.md](PRUEBAS.md).

## Aprobación técnica de Banking Intelligence V0.1 · 29 de noviembre de 2026

Angie aprobó las siguientes decisiones del [diseño BI-02](BI_V01_TECHNICAL_DESIGN.md) publicado en [el commit `638fc05`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/638fc05fb72cc27f6e786d6360240327e53140a1).

| Decisión | Alcance aprobado |
| --- | --- |
| Identidad y deduplicación | Distinguir un movimiento de sus observaciones. Reconocer recargas, usar el ID bancario confiable o una correspondencia explícita y reservar los candidatos ambiguos para revisión. Conservar pagos legítimos con fecha e importe iguales. [Contrato](BI_MOVEMENT_CONTRACT.md) |
| Perfil CSV inicial | Usar UTF-8, coma como delimitador, fechas ISO, punto decimal e importe firmado en los archivos sintéticos de referencia. Conservar referencias como texto y separar las incidencias de entrada. [Datos de prueba](BI_TEST_CASES.md#datos-de-prueba) |
| Taxonomía y evidencia | Usar naturaleza, actividad, categoría y subcategoría. Explicar sugerencias con reglas locales y confianza cualitativa. Conservar las partidas sin clasificar y señalar las contradicciones para revisión. [Taxonomía y reglas](BI_CLASSIFICATION_TAXONOMY.md) |

La implementación del piloto, su ejecución de pruebas y la aceptación de estabilización siguen registradas en el [roadmap](ROADMAP.md#secuencia-de-banking-intelligence). El piloto conserva el alcance de una cuenta sintética en VES y clasificación de solo lectura.
