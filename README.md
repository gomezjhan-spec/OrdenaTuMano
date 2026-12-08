# Ordena tu mano

Proyecto 1 · Análisis y Diseño de Algoritmos · Universidad del Valle · Grupo 1

Juego de cartas para un humano contra la computadora con ordenamientos propios,
visualización de operaciones, sonido opcional y laboratorio reproducible.

## Instalación (Windows PowerShell)

```powershell
git clone https://github.com/gomezjhan-spec/OrdenaTuMano.git
cd OrdenaTuMano
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Python 3.10+ con Tkinter. El sonido se sintetiza en Windows sin recursos de terceros;
en otros sistemas la aplicación funciona sin audio. No requiere servidor ni base de datos.

## Controles

Roba del mazo o del descarte, luego pulsa una carta de tu mano para descartarla.
Gana quien termine su turno con escalera de cuatro cartas del mismo palo y trío
de igual valor, con siete cartas distintas. El as vale 1; no hay vuelta de K a A.
Si el mazo se agota sin ganador, hay empate.

La CPU conserva su mano en orden de llegada y ordena una copia temporal completa antes de cada descarte. Puede robar del descarte en rondas pares si estima que es útil, y prioriza
descartes ganadores. Las animaciones de la CPU revelan temporalmente sus cartas
para fines pedagógicos; pueden desactivarse. Los contadores excluyen el reparto,
cuentan una comparación entre claves como una operación y cada intercambio como un
movimiento. Los tiempos de juego incluyen instrumentación y, con trazas activadas,
su registro; no son una comparación experimental controlada.

## Consola, pruebas y laboratorio

```powershell
python main.py --consola
python -m unittest pruebas -v
python laboratorio.py --rapido
python laboratorio.py
```

El laboratorio completo realiza 24 mediciones: cuatro tamaños, tres escenarios,
dos algoritmos. Emplea permutaciones de claves distintas que representan valores
ordenables de manos simuladas; la semilla 42 permite reproducir las entradas.
La generación, copia, validación y gráficas quedan fuera de la medición. Los
tiempos dependen de la máquina. Una ejecución por configuración; no se presentan
como promedios de varias corridas. Genera CSV y tres PNG en resultados/.

## Arquitectura

- algoritmos.py: Insertion Sort, Selection Sort, Fisher-Yates y trazas opcionales.
- cartas.py: baraja, combinaciones y heurística.
- juego.py: máquina de estados y estadísticas.
- interfaz.py: Tkinter, cartas, controles y laboratorio en hilo independiente.
- sonidos.py: tonos WAV originales generados localmente.
- consola.py: alternativa sin GUI.
- laboratorio.py: experimentos y gráficas.
- pruebas.py: pruebas automáticas.
- docs/analisis.md: fundamentos matemáticos.

## Referencias

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2001).
*Introduction to Algorithms* (2nd ed.). MIT Press.

## Experiencia visual v3

Cartas vectoriales de esquinas suaves, mesa estilizada, indicadores por algoritmo, animación interpolada de intercambios y volumen ajustable. Se puede pulsar directamente el mazo o el descarte. Los sonidos son originales, sintetizados en Python; no incluyen música ni archivos de terceros. En sistemas sin winsound se mantiene el modo silencioso.

## Baraja clásica

El juego incluye una baraja ilustrada de dominio público (SVGCards, Saul Spatz; figuras de Byron Knoll). La lámina local se recorta y se escala mediante Pillow, con índices tradicionales y figuras ilustradas. Consulta assets/cartas/CREDITOS.md. Tras actualizar, ejecuta `python -m pip install -r requirements.txt`.

## Dos jugadores locales

Desde el menú elige **Dos jugadores locales**. Jugador 1 mantiene su mano mediante Insertion Sort; Jugador 2 usa Selection Sort completo cada vez que roba. El modo obligatorio contra CPU sigue disponible. Al alternar se ocultan ambas manos y el siguiente jugador debe pulsar **Mostrar mi mano**. No se necesita red. En consola: `python main.py --consola --dos-jugadores`. Cada robo muestra comparaciones e intercambios de ese turno, incluso sin animación. Los totales finales son independientes.

## Verificación de entrega

Consulta [la matriz de cumplimiento](docs/verificacion.md). El reparto inicial verifica victoria; si ambas manos ganan simultáneamente se declara empate. La CPU ordena una copia de trabajo para decidir su descarte; el algoritmo de selección sigue siendo in situ y O(1) auxiliar, mientras la copia del motor cuesta O(n). La revelación final de la CPU no se contabiliza en las métricas. Los dos modos están disponibles en el menú y por consola.
