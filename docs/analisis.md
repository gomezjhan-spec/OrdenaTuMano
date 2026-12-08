# Fundamentos del análisis

## Convención

n es el número de claves. Se cuentan comparaciones de claves e intercambios,
no evaluaciones de condiciones de control. La memoria de entrada no se incluye
en el espacio auxiliar. El laboratorio no registra trazas.

## Insertion Sort

Invariante del ciclo externo: antes de la iteración j, el prefijo A[0:j] está
ordenado y es una permutación del prefijo original.
Inicialización: j=1, un elemento ya está ordenado.
Mantenimiento: los intercambios adyacentes desplazan la clave hacia la izquierda
hasta su posición, preservando los elementos y orden del resto del prefijo.
Terminación: j=n, toda la lista está ordenada.

Si t_j es el número de evaluaciones de la condición del while, incluyendo la
última cuando corresponde, el costo se expresa como suma de costos constantes
del ciclo externo y costos proporcionales a la suma de t_j. En esta versión
con break, las comparaciones de claves se cuentan explícitamente: una por
comparación con el predecesor, nunca por una prueba de índice.

Mejor caso: n−1 comparaciones, cero intercambios; Θ(n).
Peor caso: cada clave cruza j anteriores; C(n)=C(n−1)+(n−1), C(1)=0.
Expansión: C(n)=(n−1)+(n−2)+...+1=n(n−1)/2.
Sustitución: si C(n−1)=(n−1)(n−2)/2, al sumar n−1 se obtiene n(n−1)/2.
Caso base C(1)=0. Por inducción vale para todo n≥1.
Promedio bajo permutaciones equiprobables de claves distintas: cada pareja
es una inversión con probabilidad 1/2. E[M]=n(n−1)/4 intercambios.
Las comparaciones son los intercambios más las comparaciones finales exitosas
para detener la inserción. E[C]=n(n−1)/4+n−H_n, donde H_n es la suma armónica:
en la iteración j, la clave es mínimo del prefijo con probabilidad 1/(j+1).
Por tanto Θ(n²).

Insertar una carta en una mano ordenada de n cartas: entre 1 y n comparaciones
para n≥1, cero a n intercambios. O(n). En k robos con mano de tamaño acotado
por n, el costo total es O(kn). El append tiene costo amortizado O(1).

## Selection Sort

En cada iteración i busca el mínimo de las posiciones i...n−1 y lo coloca en i.
Invariante: antes de i, el prefijo contiene los i mínimos ordenados.
El mínimo del sufijo extiende el prefijo; al terminar toda la lista está ordenada.

C(n)=sumatoria desde i=0 hasta n−2 de (n−i−1)=n(n−1)/2 en todos los casos.
También satisface C(n)=C(n−1)+n−1, resuelta por expansión y sustitución arriba.
Máximo n−1 intercambios; cero si está ordenada. Por tanto O(n) intercambios.
Para n≥2, n²/4 ≤ n(n−1)/2 ≤ n²/2.
Con c1=1/4, c2=1/2 y n0=2, se prueban Ω(n²), O(n²) y Θ(n²).

## Espacio y otros costos

Ambos ordenamientos completos usan O(1) espacio auxiliar sin trazas.
Las trazas guardan copias de estados; si se registran q eventos de tamaño n,
su costo adicional es O(qn). Solo se usan sobre manos de hasta ocho cartas.
Fisher-Yates recorre n−1 posiciones: Θ(n), O(1) auxiliar.
La detección de escalera revisa ventanas de cuatro en O(n). Un arreglo de 14
frecuencias detecta tríos; quitar una escalera modifica cuatro frecuencias.
Los índices devueltos son como máximo siete; el espacio auxiliar es O(1)
para la baraja fija. La heurística de descarte considera n candidatos y
recorre la mano para cada uno: O(n²). Se mide separadamente del ordenamiento.

## Interpretación experimental

Selection Sort debe coincidir exactamente con n(n−1)/2 comparaciones.
Insertion Sort ordenado debe coincidir con n−1; inverso, con n(n−1)/2.
En aleatorio, la curva esperada es cuadrática pero cada permutación fluctúa.
Las curvas de tiempo pueden diferir por costos constantes e instrumentación.
No se puede afirmar que una estrategia siempre gana una partida: el resultado
depende de las cartas y decisiones. El laboratorio compara entradas idénticas.

Referencia: Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2001).
*Introduction to Algorithms* (2nd ed.). MIT Press.

## Modalidades y espacio del motor

El modo local asigna Insertion Sort al Jugador 1 y Selection Sort completo al Jugador 2, que elige su descarte manualmente. Ambas manos visibles están ordenadas. El modo CPU conserva el orden de llegada de la mano interna y ordena una copia temporal antes de decidir; esa copia del motor cuesta O(n), distinta del espacio auxiliar O(1) de Selection Sort en sí. La revelación final y el reparto quedan fuera de los contadores. El análisis de los algoritmos y los experimentos no cambia con el modo de juego.
