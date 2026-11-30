# Banking Intelligence V0.1 · Integración de historial BI-05B

**TESORIQ PRO · 29 de noviembre de 2026.** La candidata `tesoriq/bi-integracion-historial` conecta el historial con el menú existente. El piloto se probó en local con cierres sintéticos en VES. La activación en Streamlit Cloud requiere una autorización independiente.

## Versiones y alcance

| Referencia | Commit verificado en GitHub | Relación |
| --- | --- | --- |
| Rama registrada de Streamlit Cloud | [`d58383f`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/d58383f8807088f5016aa454d6c485e65d2573a5) | Es ancestro de BI-05A. La punta de GitHub está verificada. El SHA servido en Streamlit Cloud sigue pendiente de confirmación. |
| Integración BI-05A | [`f74b592`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/f74b5925e9e090e6601e6e8de2ad75d93c01d1f7) | Base directa de la candidata. Su interfaz de aplicación coincide con la versión de estabilización. |
| UI Premium | [`21ed47c`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/21ed47c0c01f9f95ee748f756f0f0dc34f6c795f) | Rama concurrente. Si llega primero al entorno activo, se debe revisar la integración de los cambios en `aplicacion.py` e `interfaz.py`. |

La vista utiliza la modalidad M1. M2 y M3 continúan en el [laboratorio independiente](BI_V01_LAB.md). Las escrituras de categorías, la edición de cierres desde BI y las llamadas externas quedan fuera del piloto. [Matriz de datos históricos de BI-05A](BI_V01_INTEGRATION_REPORT.md#matriz-de-compatibilidad)

## Qué verá la persona usuaria

1. Tras iniciar sesión, abre **Inteligencia bancaria** en el menú existente. A las cuentas sin un perfil habilitado les aparece **Próximamente**.
2. La pantalla muestra el alias VES del piloto y un desplegable con fecha UTC e identificador de cada cierre disponible. Selecciona un cierre para calcular los indicadores.
3. La vista presenta entradas, salidas, total firmado, evaluación, confirmación, conciliación y evidencia. Cuando el historial carece del vínculo necesario, el estado de conciliación se muestra como **Desconocido**. Las observaciones de identidad dudosa quedan visibles fuera del total.
4. **Orden de importes** ordena por valor decimal y la tabla conserva los centavos. Los filtros afectan las filas visibles. Los indicadores corresponden al cierre completo.

## Condiciones de lectura

- La aplicación usa el ID del usuario activo validado en el servidor. Los parámetros de la URL carecen de autoridad sobre el propietario y sobre el cierre.
- El servidor autoriza cierres concretos para una única cuenta VES por usuario. Cada consulta vuelve a comprobar propietario y estado activo en PostgreSQL, incluso para administradores. La selección de pantalla queda limitada a la intersección entre las dos fuentes.
- La consulta de listado devuelve únicamente identificadores y fechas. El payload se lee tras una selección explícita. Las conexiones del módulo marcan la transacción como de solo lectura. El resultado se recalcula por interacción y permanece en el recorrido de la sesión, sin una caché compartida. [Control de acceso de transacciones en PostgreSQL](https://www.postgresql.org/docs/17/sql-begin.html)
- El historial vigente carece de una asociación verificable de cuenta. El responsable de pruebas debe confirmar el origen sintético y la pertenencia a una cuenta VES antes de autorizar cada cierre. La configuración identifica el alcance del piloto. La base desplegada y el modelo por empresa requieren su propia validación.

## Configuración local y pruebas

La configuración `TESORIQ_BI_HISTORIAL` acepta una cadena JSON desde una variable de entorno o los secretos de Streamlit. La variable de entorno tiene prioridad. Un valor ausente, inválido o sin perfil para la cuenta deja la vista como **Próximamente**. Este ejemplo usa IDs ficticios de usuario y cierre, y un alias sintético.

```powershell
$env:TESORIQ_BI_HISTORIAL = '{"1":{"cuenta":"CTA-SIM","cierres":["cierre_a"]}}'
```

Desde la raíz del repositorio, las pruebas predeterminadas preparan sus propios historiales sintéticos. Las pruebas optativas de PostgreSQL necesitan los binarios `initdb` y `pg_ctl` en Linux. Crean un servidor temporal en `127.0.0.1`, con credenciales generadas durante la ejecución, y lo eliminan al terminar. Usan exclusivamente su propia instancia.

```powershell
python -m pip install -r requirements.txt "streamlit==1.67.0"
python -m unittest discover -s tests -v
```

```bash
TESORIQ_PRUEBA_PG_BIN="$(pg_config --bindir)" python -m unittest discover -s tests -v
```

Para recorrer la interfaz con un PostgreSQL de prueba que ya tenga cierres sintéticos, configura sus datos de conexión local en `TESORIQ_DATABASE_URL` y el alcance anterior con sus propios identificadores de prueba. Ejecuta `python -m streamlit run aplicacion.py --server.address 127.0.0.1 --browser.gatherUsageStats false`. Abre la URL local que aparece en pantalla y sigue el recorrido de la sección anterior.

| Evidencia | Resultado |
| --- | --- |
| Regresión de BI-05A | Pasaron sus **52 pruebas**, incluidas C1–C4, BI-03 y las tres modalidades del laboratorio. |
| Nueve pruebas nuevas de la vista | Pasaron el cierre de sesión, la revocación, el acceso por propietario, la prueba de administrador, la configuración ausente o inválida, los parámetros de URL, el retiro de un cierre, el orden exacto de importes y la preservación de los payloads. |
| PostgreSQL 17.12, rol de aplicación sintético | Pasaron **2 pruebas adicionales** de la app y de las consultas. El cierre sintético produjo **4 movimientos, 1.000,00 VES de entradas, −215,00 VES de salidas y 785,00 VES de total**. El motor confirmó la transacción de solo lectura y rechazó una sentencia de escritura. |
| Conjunto local | **63 de 63 pruebas aprobadas** con Python 3.12.14, Streamlit 1.67.0 y PostgreSQL optativo habilitado. |
| Chromium 158 con Streamlit y PostgreSQL locales | En escritorio se comprobaron dos sesiones independientes, la selección de cierres, los indicadores, la tabla, la evidencia, el acceso del administrador y el cierre de sesión. En 390×844 se comprobó la pantalla de acceso. |
| Aceptación en Streamlit Cloud | EST-01 y EST-02 siguen pendientes en nube. EST-03 y EST-04 conservan su evidencia parcial. [Detalle de los cuatro requisitos](BI_V01_INTEGRATION_REPORT.md#pruebas-y-controles) |

## Actualización y restauración futuras

1. Registrar el commit activo y confirmar el estado de UI Premium, de EST-01 a EST-04 y de los permisos efectivos del rol en Supabase. Revisar el alcance con los identificadores sintéticos aprobados antes de activar el piloto.
2. Con autorización de publicación, incorporar la candidata al código de la rama que ya usa la aplicación de Streamlit Cloud. Conservar la URL y revisar que la ruta permanezca en **Próximamente** hasta habilitar expresamente el perfil sintético.
3. Validar acceso y navegación, selección del cierre propio, segunda cuenta, rol administrador, revocación, totales y regresión de conciliación. Registrar por separado lo comprobado en Streamlit Cloud.
4. Ante un problema de la vista, desactivar su configuración en el entorno asignado y verificar que vuelva **Próximamente**. Si se necesita restaurar el código, preparar un commit de reversión sobre la rama del despliegue según el punto de recuperación autorizado. Esta entrega se revierte en configuración o código.
