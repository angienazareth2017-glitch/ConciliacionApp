# Diagnóstico técnico y funcional de TESORIQ PRO

## Banking Intelligence · Vista histórica BI-05B

La candidata integra la lectura de cierres propios en **Inteligencia bancaria**. Cada usuario del piloto requiere una asignación de cierres sintéticos a una única cuenta VES. El recorrido y el aislamiento se verificaron en local, incluido PostgreSQL 17.12. La publicación en Streamlit Cloud sigue pendiente. [Informe BI-05B](BI_V01_HISTORIAL.md)

## Banking Intelligence · Preparación BI-05A

El adaptador histórico verifica alcance y propiedad de solo lectura con datos sintéticos. La visualización corregida funciona en el laboratorio. La aplicación activa queda fuera de BI-05A y la aceptación en nube conserva su estado. [Matriz y alcance](BI_V01_INTEGRATION_REPORT.md)

## Banking Intelligence · Laboratorio BI-04

La rama derivada de BI-03 incorpora [un laboratorio Streamlit de solo lectura](BI_V01_LAB.md) para datos sintéticos en VES. La app activa y la navegación productiva quedan fuera de esta entrega. La [evidencia de pruebas](PRUEBAS.md#bi-04--laboratorio-experimental) es local.

## Banking Intelligence · Diseño técnico BI-02

El primer piloto ya tiene una propuesta de [diseño técnico](BI_V01_TECHNICAL_DESIGN.md), [contrato](BI_MOVEMENT_CONTRACT.md), [taxonomía](BI_CLASSIFICATION_TAXONOMY.md) y [casos sintéticos](BI_TEST_CASES.md). En `tesoriq/banking-intelligence-v01`, derivada de `d58383f`, quedaron [aprobadas la política de identidad y deduplicación, el perfil CSV inicial y la taxonomía con sus reglas de evidencia](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026). El piloto Python BI-03 está implementado y verificado localmente con datos sintéticos. La incorporación a Streamlit espera autorización. [Informe](BI_V01_PILOT_REPORT.md) El [estado de estabilización](PRUEBAS.md#revisión-bi-02--29-de-noviembre-de-2026) diferencia la evidencia local y la evidencia parcial de la app existente.

## Actualización de estabilización

La rama `tesoriq/cierre-estabilizacion` corrige el indicador «Activo/Inactivo» del panel de usuarios. La suite automatizada local pasó 4 de 4 casos e incluye aislamiento por propietario, roles, revocación y un recorrido completo de conciliación. Las pruebas no se conectaron a Supabase. EST-01, EST-02 y EST-03 siguen pendientes de aceptación en Streamlit Cloud. [Resultados y prueba guiada](PRUEBAS.md#cierre-de-estabilización--28-de-noviembre-de-2026)

Las secciones siguientes conservan el diagnóstico de la línea base `dad62ec`, previo a esa corrección.

## Resumen ejecutivo para compartir con ChatGPT

TESORIQ PRO tiene una versión de prueba en Python, Streamlit y PostgreSQL administrado en Supabase. La usuaria confirmó acceso en la app de prueba tras crear el administrador y el rol de conexión. La rama de estabilización incorpora el tema visual, la lectura de CSV y el guardado persistente de usuarios y cierres. `main` conserva la versión SQLite. Falta registrar la aceptación de persistencia e independencia de los historiales en el despliegue de prueba tras un reinicio.

El motor C1–C4 sigue siendo la base de conciliación. Una conciliación guardada conserva movimientos normalizados y su consolidado. Esa información permite probar una clasificación de solo lectura y diseñar el futuro flujo de efectivo. La base actual guarda los movimientos dentro de cada cierre y puede contener el mismo movimiento en varios cierres. Carece de identificadores persistentes por cuenta, catálogo de importaciones, membresías de empresa y trazabilidad de cambios de categoría.

**Decisión solicitada para la siguiente etapa:** aprobar primero un piloto de clasificación explicable y de solo lectura para una cuenta en VES, con datos sintéticos. Antes de implementarlo, cerrar la prueba de persistencia en la nube y aprobar el detalle mínimo de datos, las categorías, las excepciones y el aislamiento. Antes de usarlo con clientes o elaborar cifras de flujo, resolver identidad del movimiento, duplicados, transferencias propias, historial de correcciones y acceso por empresa.

## Alcance y evidencia

Se auditó el commit `dad62ec0978cbc30fbf33f189384e89a64ae249c` de la rama `tesoriq/estabilizacion-persistencia-contraste`. Frente a `main` en `da354ae`, la rama añade la persistencia PostgreSQL, la preparación privada del administrador, la migración desde SQLite, cambios de interfaz e importación, y el certificado público para TLS. `conciliar.py` y `tasas.py` coinciden con los de `main`. Se usó la rama de prueba como línea base porque incluye las modificaciones de persistencia solicitadas. La configuración privada del despliegue y el catálogo real de Supabase quedan fuera de la evidencia directa.

En este informe, **implementado** significa que existe en el código. **Verificado** se reserva para un caso y entorno con evidencia concreta. **Pendiente** indica trabajo o verificación que falta. **Propuesto** identifica un diseño para aprobación. Los resultados del diagnóstico están en [PRUEBAS.md](PRUEBAS.md).

## Estado por funcionalidad

| Funcionalidad | Estado y alcance comprobado |
| --- | --- |
| Acceso y administración de cuentas | Implementados inicio, cierre, caducidad por inactividad y dos roles. Acceso en nube reportado por Angie. Alta única, desactivación y revocación comprobadas localmente en la etapa anterior. |
| Persistencia de cuentas y cierres | Implementada en PostgreSQL en la rama de prueba. La prueba anterior con PostgreSQL local confirmó reinicio de Streamlit, migración sintética y diez cuentas con historiales separados. Falta comprobarlo tras un reinicio de la app de prueba en nube. |
| Separación por persona y empresa | La aplicación filtra los cierres por la cuenta autenticada. Pendientes el aislamiento de datos en la base de datos, el modelo por empresa y una bitácora de operaciones. |
| Importación bancaria y contable | Implementadas la lectura de XLSX, XLS y CSV, la vista previa, el mapeo de columnas y la carga por origen. CSV y XLSX comprobados con datos sintéticos. XLS y variantes de exportación de cada banco o SAP requieren cobertura adicional. |
| Saldos iniciales, motor y partidas pendientes | Implementados la comparación opcional de saldos, cruces C1 y C2, propuestas C3 y C4, reversos y anulaciones. C3 y C4 son heurísticas del motor que requieren aprobación. C1–C4 y aprobación en memoria comprobadas en esta auditoría. |
| Clasificación y consolidado | Existen reglas fijas por descripción y signo, distribuciones por naturaleza y por descripción, y exportación XLSX. Se verificaron comisiones bancarias y financieras en ejemplos concretos. La pantalla Reglas permite añadir reglas y etiquetas a la sesión, sin conectarlas al motor. |
| Historial | Permite guardar, consultar, editar, exportar, borrar o intentar reabrir un cierre. Las filas editadas son parte del consolidado y la reapertura recalcula desde los movimientos guardados. La edición concurrente y la equivalencia de reaperturas antiguas están pendientes de verificar. |
| Tasas y maestros | Las tasas BCV y las cuentas bancarias de la interfaz viven en la sesión. Se comprobó conversión USD con una tasa sintética. La opción «Estados de cuenta» se ofrece en navegación, sin una vista propia localizada. |
| Contraste e interfaz | Tema claro de marca y estilos ajustados. El aviso «No hay conciliaciones recientes» se comprobó en Chromium local con contraste de 6,70:1. Falta documentar el resultado en la app de prueba de Streamlit. |
| Asistente y reportes | El botón de análisis puede enviar descripciones, montos agregados y la consulta a un servicio externo compatible con el SDK de OpenAI. Existen salidas Word, Excel y Markdown según la respuesta. Su operación en esta versión de nube y el tratamiento de datos del proveedor no se verificaron. |
| Módulos del roadmap | Inteligencia bancaria dedicada, Cash Flow histórico, Treasury, Forecast e Intelligence quedan pendientes. |

## Riesgos y deuda técnica

| Hallazgo | Impacto para finanzas |
| --- | --- |
| El panel de usuarios aplica un mapeo de enteros a valores booleanos. | Se reprodujo que el estado puede quedar en blanco. El indicador visual debe probarse por separado de la autorización real de la cuenta. |
| Las consultas del historial filtran por usuario en Python/SQL, con un rol de servicio que opera sobre toda la tabla. | Un error futuro en el filtro podría exponer datos de otra cuenta. Antes de clientes o empresas debe añadirse una barrera comprobable de autorización en la capa de datos. |
| El historial admite actualización y borrado sin versiones ni registro de quién cambió qué. | Ajustes concurrentes pueden sobrescribirse. Es difícil reconstruir una cifra publicada si alguien edita o elimina el cierre. |
| El cierre serializa movimientos normalizados y deja fuera metadatos de la fila, lote y relación durable con una cuenta. | La reapertura puede variar respecto del cierre original. Dos cierres superpuestos pueden duplicar ingresos y egresos al consolidarlos. |
| Algunas categorías se infieren por el nombre de un banco. | Una descripción con un banco puede ser pago a terceros o comisión. Un traspaso propio requiere evidencia de ambas cuentas o confirmación. |
| El motor usa `Decimal` para montos, pero el consolidado convierte parte de ellos a `float`. | Agregar por moneda o calcular una posición exige acordar exactitud, redondeo y tratamiento de tasas ausentes. |
| La app maneja fallas de base de datos con un mensaje genérico. No hay flujos versionados de CI, recuperación de cuenta, control explícito de intentos ni MFA. | El diagnóstico operativo y la respuesta ante incidentes dependen de procedimientos manuales. Las dependencias por rango pueden variar entre despliegues. |
| El asistente envía información fuera de la app al pedir análisis y el contenedor de desarrollo desactiva protecciones web en su comando de arranque. | Se requiere un entorno de despliegue endurecido y una decisión previa sobre datos que pueden enviarse y bajo qué condiciones. |

## Reutilización del historial

**Sí, bajo condiciones.** Hay datos suficientes para leer cierres de una cuenta y mostrar sugerencias exploratorias sobre sus movimientos guardados. Antes de producir un flujo histórico, se necesita una capa de movimientos con identidad estable, procedencia y alcance por cuenta y período. Hay que separar los movimientos de banco, el mayor usado como evidencia contable y el resultado de la conciliación. Los registros sin detalle pueden seguir visibles como cierres históricos y quedar excluidos de cálculos que requieren partidas.

Para comenzar con una sola cuenta, se puede trabajar con copias sintéticas y conservar el cierre original como evidencia. Si se incorporan varias cuentas, el flujo de la empresa debe quitar los dos lados de traspasos propios confirmados al consolidar, contar comisiones por separado y dejar visibles los casos ambiguos para revisión. Consulta el [contrato propuesto y los criterios](REQUERIMIENTOS.md).

## Dictamen de preparación

**La app está preparada para diseñar el módulo. La implementación queda pendiente de aprobación y del cierre de los requisitos de entrada.** Primero hay que completar la aceptación en Streamlit Cloud y acordar la fuente de datos, la cuenta y moneda piloto, la taxonomía, la identidad de movimiento y los casos sintéticos esperados. Con eso se puede autorizar un piloto de clasificación de solo lectura. Persistir categorías, habilitar datos de clientes o publicar cifras de Cash Flow exige resolver además aislamiento, trazabilidad, deduplicación y calidad de saldos y tipos de cambio.

Fuentes del repositorio en la línea base [dad62ec](https://github.com/angienazareth2017-glitch/ConciliacionApp/tree/dad62ec0978cbc30fbf33f189384e89a64ae249c). Consulta también [arquitectura](ARQUITECTURA.md), [pruebas](PRUEBAS.md), [backlog](BACKLOG.md) y [decisiones](DECISIONES.md).
