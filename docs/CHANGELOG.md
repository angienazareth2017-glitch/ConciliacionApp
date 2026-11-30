# Historial de cambios de TESORIQ PRO

## 29 de noviembre de 2026 · Vista histórica BI-05B

- Conecta **Inteligencia bancaria** con la lectura de cierres propios autorizados en la rama candidata.
- Reutiliza las tarjetas y la evidencia del laboratorio. Incorpora orden decimal exacto en el visor del historial, autorización de cierres por configuración y transacciones de solo lectura. [Informe](BI_V01_HISTORIAL.md)

## 29 de noviembre de 2026 · Preparación de integración BI-05A

- Añade lectura de cierres propios y un adaptador de JSON histórico sin escritura.
- Corrige el orden de importes y mejora el contraste del laboratorio. [Informe](BI_V01_INTEGRATION_REPORT.md)

## 29 de noviembre de 2026 · Laboratorio experimental BI-04

- Añade un visor local de las tres modalidades de Banking Intelligence con datos sintéticos, filtros y evidencia.
- Presenta por separado la revisión de identidad, la evaluación, la confirmación y la conciliación. [Guía y alcance](BI_V01_LAB.md)

## 29 de noviembre de 2026 · Piloto local BI-03

- Implementa el paquete Python local con tres modalidades sintéticas, identidad, evidencia y clasificación trazable de solo lectura.
- Pasan 24 casos BI, cuatro controles C1–C4 y cinco pruebas existentes de la aplicación. [Informe y reproducción](BI_V01_PILOT_REPORT.md)
- La integración en Streamlit queda pendiente de autorización.

## 29 de noviembre de 2026 · Diseño BI-02 y aprobación técnica

- Documenta el piloto de lectura de una cuenta sintética en VES, las tres modalidades, la identidad de movimientos y la precedencia de evidencia.
- Añade un contrato, taxonomía de cuatro niveles y 24 casos de aceptación previstos. Registra la evidencia disponible para EST-01 a EST-04.
- Angie aprueba la política de identidad y deduplicación, el perfil CSV inicial y la taxonomía con sus reglas de evidencia. La implementación queda pendiente. [Registro de aprobación](DECISIONES.md#aprobación-técnica-de-banking-intelligence-v01--29-de-noviembre-de-2026)

## 28 de noviembre de 2026 · Cierre de estabilización en pruebas

- El panel Usuarios muestra «Activo» e «Inactivo» para los valores booleanos de PostgreSQL.
- Se añade una suite local que reproduce el defecto original y comprueba estados, permisos, aislamiento y regresión de conciliación. Resultado antes de la corrección, 3 de 4. Después, 4 de 4.
- Se publica el procedimiento de aceptación de EST-01 a EST-03. La ejecución en nube queda pendiente. [Evidencia y guía](PRUEBAS.md)

## 28 de noviembre de 2026 · Plan maestro y documentación

- Se fija `dad62ec` como línea base del diagnóstico de la rama de estabilización.
- Se incorporan instrucciones de colaboración, visión, roadmap, diagnóstico, arquitectura, requisitos, backlog, pruebas y decisiones.
- Se registran los resultados sintéticos de C1–C4, importación y exportación, y las limitaciones en el estado de usuarios y la serialización de movimientos.
- El alcance de esta entrega es documental.

## 28 de noviembre de 2026 · Certificado para el despliegue de prueba

- `dad62ec` añade el certificado público de Supabase a la rama de estabilización.
- La preparación de la base, la cuenta administradora y la conexión reportada corresponden al entorno de pruebas de la usuaria. La persistencia después de reiniciar la app queda por documentar.

## 26 de noviembre de 2026 · Acceso, persistencia y contraste

- `6bee185` traslada cuentas e historial de SQLite a PostgreSQL e incorpora el aprovisionamiento privado y una ruta de migración.
- Incorpora el tema Streamlit, ajustes de contraste y lectura de CSV. El motor C1–C4 y el módulo de tasas conservan su código respecto de `main`.
- Verificado en pruebas locales con datos sintéticos. Detalle en [PRUEBAS.md](PRUEBAS.md).

## Línea anterior en main

- `da354ae` usa SQLite local y contiene el banco sintético de rendimiento. El almacenamiento local no tiene persistencia garantizada en Streamlit Community Cloud. [Guía oficial de conexiones de Streamlit](https://docs.streamlit.io/develop/concepts/connections/connecting-to-data)
