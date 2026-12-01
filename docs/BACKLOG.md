# Backlog de TESORIQ PRO

La prioridad indica el orden técnico recomendado. El alcance funcional de BI-001 a BI-014 está aprobado. Cada implementación y cambio de persistencia requiere autorización técnica.

| Prioridad | Trabajo | Estado | Cierre esperado |
| --- | --- | --- | --- |
| P0 | Aceptación del despliegue | Evidencia parcial en Streamlit Cloud | Completar EST-01 a EST-03 en el entorno autorizado y registrar EST-04, incluidos respaldo y restauración. [Estado y evidencia](PRUEBAS.md#revisión-bi-02--29-de-noviembre-de-2026). |
| P0 | Estado visible en Administración de usuarios | Corregido y verificado localmente | Verificar las etiquetas «Activo» e «Inactivo» en el navegador de la app de prueba. |
| P1 | Contrato de movimiento, procedencia e identidad | Política BI-02 aprobada · BI-003, BI-005 y BI-008 | Verificar la [política de identidad y deduplicación](BI_MOVEMENT_CONTRACT.md#política-aprobada-de-identidad-y-deduplicación), incluidos los registros incompletos o ambiguos. |
| P1 | Taxonomía y pruebas sintéticas de clasificación | [Taxonomía y reglas aprobadas](BI_CLASSIFICATION_TAXONOMY.md) · BI-001, BI-002, BI-013 y BI-014 | Pasaron los [24 casos sintéticos](BI_V01_PILOT_REPORT.md#resultados-individuales) en local. |
| P1 | Piloto de lectura de movimientos | Motor local implementado · T01–T24 aprobados en local | BI-04 ofrece un [laboratorio local de solo lectura](BI_V01_LAB.md). La incorporación productiva requiere autorización posterior. [Informe BI-03](BI_V01_PILOT_REPORT.md) |
| P1 | BI-05A · Adaptador de historial y preparación | Verificado localmente con historiales sintéticos | Lectura por propietario y cuenta, controles decimales e incidencias. [Informe](BI_V01_INTEGRATION_REPORT.md) |
| P1 | BI-05B · Vista de historial en la aplicación | Verificada en candidata local | Contrastar permisos efectivos y requisitos de nube antes de habilitar el perfil sintético en la aplicación activa. [Alcance y pruebas](BI_V01_HISTORIAL.md) |
| P1 | Aislamiento por empresa y bitácora | Diseño pendiente · BI-005 y BI-009 a BI-012 | Aprobar empresas, permisos y registro de cambios antes de manejar datos de clientes o escribir categorías y reglas privadas. |
| P1 | Repositorio central para las tres modalidades | Alcance funcional aprobado · implementación pendiente | Validar la propuesta de adaptadores para el conjunto temporal. Diseñar aparte la persistencia, la trazabilidad y los permisos del repositorio durable. |
| P2 | Enriquecimiento, maestro de contrapartes y homologación | Alcance funcional aprobado · implementación pendiente · BI-007 a BI-010 | Asociar el mayor más adelante al movimiento existente. Incorporar maestros y equivalencias por empresa, con evidencia y revisión de discrepancias. Depende del repositorio y de los permisos. |
| P2 | Clasificación manual y reutilización de confirmaciones | Alcance funcional aprobado · implementación pendiente · BI-011 a BI-013 | Validar edición individual y masiva, conservar las confirmaciones hasta una revisión y reutilizar solo patrones confirmados. Depende de la bitácora y el aislamiento por empresa. |
| P1 | Seguridad operativa y protección de datos | Pendiente | Acordar respaldos, restauración, recuperación de acceso, errores operativos, endurecimiento del entorno y condiciones de uso de servicios de IA. |
| P2 | Evidencia y pruebas automáticas repetibles | Pendiente | Fijar versiones aprobadas, versionar casos de prueba y ejecutar regresiones de autenticación, importación, aislamiento y exportación. |
| P2 | Validar reapertura y concurrencia del historial | Pendiente | Comprobar aprobaciones, anulaciones basadas en metadatos y revisiones simultáneas. Definir control de versiones para ajustes. |
| P2 | Modelo de cálculo para Cash Flow | Propuesto | Acordar corte, saldos, traspasos, importes sin clasificar, precisión, tasas y exportación a partir del repositorio deduplicado. |
| Posterior | Treasury, Forecast e Intelligence | Pendiente | Remitidos al [roadmap](ROADMAP.md). |
| Suspendido | Optimización para 50.000 a 200.000 movimientos | Suspendido por decisión de producto | Retomar únicamente con nueva autorización. |

El siguiente encargo técnico debería tener un solo objetivo verificable. Para el piloto, su aceptación debe indicar las categorías iniciales, los casos sintéticos, el alcance de lectura y los cambios autorizados.
