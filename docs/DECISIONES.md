# Decisiones de producto y arquitectura

| ID | Estado | Decisión |
| --- | --- | --- |
| D-01 | Aprobada | ChatGPT dirige estrategia y finanzas, Codex ejecuta el trabajo técnico autorizado y GitHub guarda cambios y evidencia. Angie aprueba decisiones e integración en `main`. |
| D-02 | Aprobada | La visión comercial se desarrolla en las seis etapas de [ROADMAP.md](ROADMAP.md). La optimización de 50.000 a 200.000 movimientos queda suspendida. Cualquier cambio al motor C1–C4 requiere autorización. |
| D-03 | Implementada en la rama de pruebas | Mantener la aplicación Streamlit y usar PostgreSQL externo en Supabase para cuentas e historial. El primer administrador se prepara en un proceso privado y el rol de servicio se configura fuera del código. La aceptación del despliegue se mantiene pendiente. |
| D-04 | Aplicada a este diagnóstico | Usar `dad62ec` como línea base porque contiene el trabajo de persistencia y el certificado. Comparar con `main` en `da354ae`. |
| D-05 | Propuesta para aprobación | Iniciar inteligencia bancaria con lectura de una cuenta en VES y datos sintéticos. Sugerir categorías deterministas, explicar cada resultado y respetar los cierres históricos. |
| D-06 | Por resolver | Elegir entre lectura adaptada del historial y un modelo normalizado de movimientos, o una transición entre ambos. Definir identificadores, deduplicación, procedencia, empresa y relaciones antes de persistir nuevas categorías. |
| D-07 | Por resolver | Definir autorización por empresa y controles de datos, revisión de categorías, registro de cambios y recuperación. La conexión compartida del prototipo requiere una política comprobable antes del uso comercial. |
| D-08 | Propuesta para aprobación | Para Cash Flow histórico, usar banco como base de efectivo y mayor para contexto. Consolidar traspasos confirmados, documentar tasas, conservar montos originales y conciliar con saldos cuando estén disponibles. |
| D-09 | Por resolver | Establecer qué datos pueden enviarse a servicios externos, con qué autorización y cómo se registrarán. El piloto de clasificación puede evaluarse con reglas locales. |

Cada decisión nueva debería registrar su responsable, alternativas consideradas, fecha y evidencia que motivó la aprobación. Los criterios comprobables se mantienen en [REQUERIMIENTOS.md](REQUERIMIENTOS.md) y [PRUEBAS.md](PRUEBAS.md).
