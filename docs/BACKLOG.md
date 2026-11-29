# Backlog de TESORIQ PRO

La prioridad indica orden recomendado. La incorporación de estos cambios requiere aprobación.

| Prioridad | Trabajo | Estado | Cierre esperado |
| --- | --- | --- | --- |
| P0 | Aceptación del despliegue de prueba | Pendiente en Streamlit Cloud | Ejecutar EST-01, EST-02 y EST-03 según la [guía](PRUEBAS.md#prueba-guiada-de-aceptación-en-streamlit-cloud). |
| P0 | Estado visible en Administración de usuarios | Corregido y verificado localmente | Verificar las etiquetas «Activo» e «Inactivo» en el navegador de la app de prueba. |
| P1 | Contrato de movimiento e identidad | Propuesto | Definir cuenta, período, origen, deduplicación y trazabilidad. Aprobar el manejo de cierres incompletos. |
| P1 | Taxonomía y banco sintético de clasificación | Propuesto | Aprobar categorías, ejemplos, excepciones y métricas de cobertura y exactitud para el piloto. |
| P1 | Capa de lectura de cierres y movimientos | Propuesto | Seleccionar el origen de datos del piloto y comprobar que la lectura respeta el propietario y conserva los cierres. |
| P1 | Aislamiento por empresa y bitácora | Pendiente | Aprobar empresas, membresías, permisos por capa y registro de acciones antes de clientes o escritura de categorías. |
| P1 | Seguridad operativa y protección de datos | Pendiente | Acordar respaldos, restauración, recuperación de acceso, errores operativos, endurecimiento del entorno y condiciones de uso de servicios de IA. |
| P2 | Evidencia y pruebas automáticas repetibles | Pendiente | Fijar versiones aprobadas, versionar casos de prueba y ejecutar regresiones de autenticación, importación, aislamiento y exportación. |
| P2 | Validar reapertura y concurrencia del historial | Pendiente | Comprobar aprobaciones, anulaciones basadas en metadatos y revisiones simultáneas. Definir control de versiones para ajustes. |
| P2 | Modelo de cálculo para Cash Flow | Propuesto | Acordar fecha de corte, origen de saldos, transferencias internas, precisión, tasas y exportación. |
| Posterior | Treasury, Forecast e Intelligence | Pendiente | Remitidos al [roadmap](ROADMAP.md). |
| Suspendido | Optimización para 50.000 a 200.000 movimientos | Suspendido por decisión de producto | Retomar únicamente con nueva autorización. |

El siguiente encargo técnico debería tener un solo objetivo verificable. Para el piloto, su aceptación debe indicar las categorías iniciales, los casos sintéticos, el alcance de lectura y los cambios autorizados.
