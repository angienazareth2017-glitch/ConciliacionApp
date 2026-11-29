# Banking Intelligence · Laboratorio experimental BI-04

**TESORIQ PRO · 29 de noviembre de 2026**

Interfaz Streamlit de **solo lectura**, disponible en la rama `tesoriq/banking-intelligence-lab` a partir del commit BI-03 [`27c39c8`](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/27c39c822a0c15210aef77dcc46ffb2192e42ab5). Este laboratorio usa exclusivamente una cuenta sintética en VES y **no es un módulo productivo**. Se ejecuta mediante `laboratorio_bi.py` como una app local independiente. No requiere cuentas, claves, base de datos, servicios de IA ni archivos externos.

## Cómo abrirlo en Windows

1. Descarga el ZIP de la rama de laboratorio desde GitHub o clónala. Si descargaste el ZIP, extráelo.
2. Abre la carpeta extraída que contiene `laboratorio_bi.py`. En el Explorador de archivos, escribe `powershell` en la barra de dirección y pulsa **Enter**.
3. Ejecuta las líneas siguientes. Si la versión comprobada de Streamlit ya está instalada en ese Python, puedes ir directamente al último comando.

```powershell
Test-Path .\laboratorio_bi.py
python -m pip install "streamlit==1.67.0"
python -m streamlit run laboratorio_bi.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

La primera línea debe mostrar `True`. Abre la dirección local que informe la consola, habitualmente `http://127.0.0.1:8501`. Conserva la ventana abierta mientras uses el laboratorio. Para detenerlo, vuelve a PowerShell y presiona **Ctrl + C**. [Referencia de ejecución de Streamlit](https://docs.streamlit.io/develop/api-reference/cli/run)

## Recorrido

| Selección | Qué comprobar |
| --- | --- |
| M1 · Cierre histórico | 4 movimientos, 1.000,00 VES de entradas, −215,00 VES de salidas y 785,00 VES de control. El detalle conserva ID legado y señala la procedencia histórica normalizada. |
| M2 · Extracto + mayor | 12 movimientos y 278,00 VES de control. Hay 9 sugerencias, 2 partidas sin clasificar y 1 en revisión de clasificación. El movimiento BN-008 muestra la contradicción de nómina frente a impuestos, con ambas fuentes. |
| M3 · Solo extracto | 12 movimientos y 278,00 VES de control. Se ven 9 sugerencias, 3 partidas sin clasificar y 0 en revisión de clasificación. |
| M1 con «Ejemplo de solapamiento (T08)» | Reutiliza BN-001 del extracto sintético existente. Se muestra 1 observación de 1.000,00 VES en revisión de identidad, con B-00001 como candidato. El control conserva los mismos 4 movimientos y 785,00 VES. |

Filtra por estado de evaluación, sentido o texto. La búsqueda examina el identificador del movimiento, descripción, referencia y categoría sugerida. Los filtros afectan la tabla y el selector de inspección. Los indicadores muestran toda la muestra de la modalidad seleccionada.

En **Evidencia del movimiento** se distinguen **evaluación**, **confirmación** y **conciliación**. Las sugerencias tienen una ruta de categoría, regla, versión, confianza, fuente, señal y localizador. El caso M2 permite inspeccionar una sugerencia con confianza alta buscando `0007`. En la muestra, todas las categorías están **sin confirmar**. El visor permite consultar los originales y los vínculos proporcionados por el motor.

## Implementación y límites

- `laboratorio_bi.py` lee los fixtures de BI-03, invoca el motor y presenta sus salidas. El ejemplo T08 usa un subconjunto de un único registro del CSV existente.
- Los importes se presentan desde decimales, con signo, dos centavos y alineación a la derecha. La búsqueda y el filtro de sentido preservan los valores decimales. La columna de importe es textual y su ordenamiento nativo es lexicográfico.
- El estilo usa la paleta de TESORIQ, Manrope e Inter locales y el recurso oficial aprobado en [UI Premium 2A](https://github.com/angienazareth2017-glitch/ConciliacionApp/commit/21ed47c0c01f9f95ee748f756f0f0dc34f6c795f). Se reutiliza solo el archivo de marca. La tabla puede desplazarse horizontalmente dentro de su contenedor en móvil. La selección de modalidad queda en la barra lateral desplegable.
- Las tres modalidades del laboratorio usan únicamente los archivos de prueba del repositorio. La pantalla carece de controles para cargar datos, guardar o confirmar categorías. La incorporación a la app en producción requiere otra autorización.

## Pruebas

```powershell
python -m unittest discover -s tests -p "test_laboratorio_bi.py" -v
python -m pip install -r requirements.txt "streamlit==1.67.0"
python -m unittest discover -s tests -v
```

La primera línea ejecuta las pruebas de presentación y necesita Streamlit. La instalación de todas las dependencias se usa para repetir el conjunto combinado con la app base. Consulta [los resultados de BI-04](PRUEBAS.md#bi-04--laboratorio-experimental).
