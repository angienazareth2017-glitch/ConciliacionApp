# Backlog de TESORIQ PRO

La prioridad indica el orden técnico recomendado. El alcance funcional de BI-001 a BI-014 está aprobado. Cada implementación y cambio de persistencia requiere autorización técnica.

| Prioridad | Trabajo | Estado | Cierre esperado |
| --- | --- | --- | --- |
| P0 | Aceptación del despliegue de prueba | Pendiente en Streamlit Cloud | Ejecutar EST-01, EST-02 y EST-03 según la [guía](PRUEBAS.md#prueba-guiada-de-aceptación-en-streamlit-cloud). |
| P0 | Estado visible en Administración de usuarios | Corregido y verificado localmente | Verificar las etiquetas «Activo» e «Inactivo» en el navegador de la app de prueba. |
| P1 | Contrato de movimiento, procedencia e identidad | Diseño pendiente · BI-003, BI-005 y BI-008 | Definir cuenta, empresa, origen, lote, identificadores, deduplicación y tratamiento de registros incompletos. |
| P1 | Taxonomía y pruebas sintéticas de clasificación | Diseño pendiente · BI-001, BI-002, BI-013 y BI-014 | Definir categorías, reglas de evidencia, confianza cualitativa, ejemplos contradictorios y casos sin clasificar. |
| P1 | Piloto de lectura de movimientos | Alcance funcional aprobado · implementación pendiente | Pasar EST-01 a EST-03 y aprobar el contrato y las pruebas. Leer una cuenta sintética en VES y explicar sugerencias sin escribir categorías ni usar IA externa. |
| P1 | Aislamiento por empresa y bitácora | Diseño pendiente · BI-005 y BI-009 a BI-012 | Aprobar empresas, permisos y registro de cambios antes de manejar datos de clientes o escribir categorías y reglas privadas. |
| P1 | Repositorio central para las tres modalidades | Alcance funcional aprobado · implementación pendiente | Diseñar la persistencia y los adaptadores de cierre, extracto y mayor. Probar cargas repetidas, partidas legítimas iguales y procedencia. Depende del contrato de identidad y del modelo de acceso. |
| P2 | Enriquecimiento, maestro de contrapartes y homologación | Alcance funcional aprobado · implementación pendiente · BI-007 a BI-010 | Asociar el mayor más adelante al movimiento existente. Incorporar maestros y equivalencias por empresa, con evidencia y revisión de discrepancias. Depende del repositorio y de los permisos. |
| P2 | Clasificación manual y reutilización de confirmaciones | Alcance funcional aprobado · implementación pendiente · BI-011 a BI-013 | Validar edición individual y masiva, conservar las confirmaciones hasta una revisión y reutilizar solo patrones confirmados. Depende de la bitácora y el aislamiento por empresa. |
| P1 | Seguridad operativa y protección de datos | Pendiente | Acordar respaldos, restauración, recuperación de acceso, errores operativos, endurecimiento del entorno y condiciones de uso de servicios de IA. |
| P2 | Evidencia y pruebas automáticas repetibles | Pendiente | Fijar versiones aprobadas, versionar casos de prueba y ejecutar regresiones de autenticación, importación, aislamiento y exportación. |
| P2 | Validar reapertura y concurrencia del historial | Pendiente | Comprobar aprobaciones, anulaciones basadas en metadatos y revisiones simultáneas. Definir control de versiones para ajustes. |
| P2 | Modelo de cálculo para Cash Flow | Propuesto | Acordar corte, saldos, traspasos, importes sin clasificar, precisión, tasas y exportación a partir del repositorio deduplicado. |
| Posterior | Treasury, Forecast e Intelligence | Pendiente | Remitidos al [roadmap](ROADMAP.md). |
| Suspendido | Optimización para 50.000 a 200.000 movimientos | Suspendido por decisión de producto | Retomar únicamente con nueva autorización. |

El siguiente encargo técnico debería tener un solo objetivo verificable. Para el piloto, su aceptación debe indicar las categorías iniciales, los casos sintéticos, el alcance de lectura y los cambios autorizados.
