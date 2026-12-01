# Trabajo en TESORIQ PRO

- Usa [la visión](docs/VISION_PRODUCTO.md), [el roadmap](docs/ROADMAP.md) y [las decisiones](docs/DECISIONES.md) como contexto. Angie aprueba las decisiones de producto y la integración en `main`.
- Trabaja en una rama independiente a partir de la versión indicada para el encargo. Registra su commit de origen. La rama de estabilización y `main` tienen capas de persistencia distintas.
- Conserva el comportamiento del motor de conciliación y las reglas C1–C4. Pide autorización antes de cambiar `conciliar.py`, ampliar el diseño aprobado o retomar las pruebas de 50.000 a 200.000 movimientos.
- Documenta y prueba con datos sintéticos. Mantén credenciales, cadenas de conexión, contenido de Secrets y datos de clientes fuera del código, ejemplos y registros del repositorio.
- Trata cada cambio de esquema, migración, operación sobre datos y despliegue como parte del alcance que se haya autorizado. Para diagnósticos documentales, usa el esquema versionado y pruebas sin escrituras en bases de datos.
- Distingue lo implementado, lo verificado y lo pendiente. Indica versión, entorno, evidencia y resultado de las pruebas. Mantén al día [el estado actual](docs/ESTADO_ACTUAL.md), [las pruebas](docs/PRUEBAS.md) y [el historial de cambios](docs/CHANGELOG.md) cuando el encargo los afecte.
- Explica decisiones y resultados en español, con ejemplos comprensibles para un equipo financiero y contable.
