# Matriz de cumplimiento · Proyecto 1

Guía del docente Armando Rosero, páginas 3–8, 3 de noviembre de 2026.

| Requisito | Implementación y evidencia |
|---|---|
| 52 cartas y Fisher–Yates propio | cartas.py, algoritmos.py; prueba de baraja única y semilla reproducible |
| Repartir, robar de ambas pilas, descartar, alternar y finalizar | juego.py, consola.py, interfaz.py; pruebas de estados y partidas completas |
| Mano humana ordenada, costo del último robo | insertar_carta y etiquetas de último robo, incluso sin animaciones |
| CPU con Selection Sort completo y estrategia de descarte | copia temporal ordenada antes de elegir; mano persistente conserva orden de llegada |
| Escalera y trío disjuntos O(n) | ventanas de cuatro y arreglo fijo de 14 frecuencias |
| Resumen final comparativo | diálogo de resultados y salida de consola |
| Dos personas | modo local adicional, cambio de turno con mano oculta; P1 inserción, P2 selección |
| Experimento 4 tamaños × 3 escenarios × 2 algoritmos | laboratorio.py, resultados de GitHub Actions 48056373869 |
| Contadores y perf_counter | algoritmos.py, juego.py y laboratorio.py |
| Correctitud y casos límite | pruebas.py; listas vacías, repetidas, ordenadas, inversas, victoria y empate |
| Análisis de costo | docs/analisis.md e informe: sumatoria, expansión, sustitución, constantes, espacio |
| Entregables | README, informe, presentación y evidencia experimental |

El núcleo académico (motor, algoritmos, cartas, consola, laboratorio, pruebas y punto de entrada) está separado de la extensión gráfica (Tkinter, naipes y audio). El total de líneas supera el rango orientativo de 400–900 al incluir la interfaz avanzada, sin cambiar el núcleo.

El modo local no necesita red ni un segundo computador. La primera mano ganadora al repartir o después de descartar gana; si ambos ganan al repartir se declara empate. La CPU ordena una copia de trabajo; el ordenamiento por selección en sí usa O(1) espacio auxiliar, la copia del juego añade O(n).
