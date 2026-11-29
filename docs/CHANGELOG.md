# Historial de cambios de TESORIQ PRO

## 29 de noviembre de 2026 · Interfaz premium 2A en revisión

- Aplica el logo oficial y mejora el acceso, el menú lateral y el dashboard. Agrupa los destinos futuros y conserva los accesos existentes de conciliaciones.
- Mejora la jerarquía visual de cifras, acciones y cierres recientes. La comparación de pendientes usa el total de las partidas de los dos orígenes del mismo cierre.
- Se publica en una rama separada para revisión. La aceptación y la incorporación a la rama desplegada están pendientes. [Sistema visual](UI_UX_DESIGN_SYSTEM.md#entrega-2a--base-y-diagnóstico)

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
