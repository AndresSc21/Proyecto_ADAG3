# Informe técnico — Entrega final

## 1. Identificación

**Proyecto:** Proyecto_ADAG3 — Ruta: aceleración bajo presupuesto y cobertura de auditoría
**Grupo:** G3
**Integrantes:** Andres Felipe Salazar y Manuel Alejandro Hurtado
**Implementación:** Python 3.10+

## 2. Formalización del problema

### 2.1 Aceleración de la cadena

La entrada contiene `n` etapas en serie, un presupuesto entero no negativo `B`
y, para cada etapa `i`, una duración normal `t_i`, un costo `c_i` y una
reducción `d_i`. Todos son enteros no negativos y `0 <= d_i <= t_i`.

La salida es un subconjunto `A ⊆ {1,...,n}` de etapas aceleradas que cumple

`Σ(i∈A) c_i <= B`

y minimiza la duración total de la cadena:

`T(A) = Σ(i=1..n) t_i - Σ(i∈A) d_i`.

Como la suma de las duraciones normales es constante, esto equivale a maximizar
`Σ(i∈A) d_i` sujeto al presupuesto. Cada etapa se puede acelerar como máximo
una vez, por lo que corresponde a Mochila 0/1 con peso `c_i` y valor `d_i`.

**Tamaño de la entrada.** En la representación binaria, además de los `n`
registros de etapas, el tamaño depende de los bits necesarios para representar
`B`, `t_i`, `c_i` y `d_i`; en la versión de decisión también se codifica `D`.
Por ello, el tamaño no se mide solo por `n`. La DP se indexa por valores
enteros hasta `B`, por lo que su tiempo es pseudo-polinomial.

**Versión de decisión (ACELERACIÓN-DEC).** Además de las etapas y `B`, se da un
umbral entero `D`. Se pregunta si existe `A ⊆ {1,...,n}` tal que
`Σ(i∈A)c_i <= B` y `Σ(i=1..n)t_i - Σ(i∈A)d_i <= D`.

### 2.2 Cobertura de auditoría

La entrada contiene un universo `U` de `r` categorías de riesgo, `n`
interacciones candidatas y, para cada interacción `j`, el subconjunto
`R_j ⊆ U` que cubre. La salida es un conjunto de índices `J` de cardinalidad
mínima cuya unión cubre el universo:

`⋃(j∈J) R_j = U`, minimizando `|J|`.

**Representación y tamaño.** Con listas explícitas dispersas, sea
`q = Σ(j=1..n)|R_j|` el número total de incidencias interacción-riesgo. Si
los riesgos se codifican con índices de `1` a `r`, la incidencia ocupa
`O(q log(r+1))` bits, más `O(n+r)` para delimitar las listas y el universo.
La versión de decisión agrega `O(log(k+1))` bits para el límite `k`. Una matriz
de incidencia densa ocupa `O(nr)` bits. Por ello, `n` y `r` no describen por sí
solos el tamaño: también importa cuántas categorías contiene cada `R_j`.

Antes de ejecutar la cobertura se comprueba la factibilidad:
`⋃(j=1..n)R_j = U`. Con matriz densa esta comprobación cuesta `O(nr)`; con
listas dispersas cuesta `O(q+r)`. Si falla, la instancia se informa como
inviable.

**Versión de decisión (AUDITORÍA-DEC).** Se recibe además un entero `k` y se
pregunta si existe `J ⊆ {1,...,n}` con `|J| <= k` y
`⋃(j∈J)R_j = U`. La versión de optimización busca minimizar `|J|`; la versión
de decisión permite expresar formalmente su NP-completitud.

La implementación base usa el algoritmo voraz que elige, en cada iteración, la
interacción que cubre más riesgos todavía no cubiertos. Optimiza la cantidad
de interacciones, no el costo; si no existe una cobertura, lo informa
explícitamente.

## 3. Prueba de NP-dureza

### 3.1 Aceleración: reducción desde Mochila 0/1

Sea una instancia de decisión de Mochila 0/1 con objetos `(w_i, v_i)`,
capacidad `W` y umbral de valor `V`: se pregunta si existe un subconjunto `S`
tal que `Σ(i∈S)w_i <= W` y `Σ(i∈S)v_i >= V`. Construimos una instancia de
ACELERACIÓN-DEC con una etapa por objeto:

`c_i = w_i`, `d_i = v_i`, `t_i = v_i`, `B = W` y
`D = Σ(i=1..n)v_i - V`.

Podemos restringir la entrada de Mochila a `V <= Σ_i v_i` sin pérdida de
NP-dureza: si no se cumple, la respuesta es trivialmente no. Así `D` es
no negativo.

Para cualquier selección `A`, su duración final es
`Σ_i v_i - Σ(i∈A)v_i`. Por tanto, `T(A) <= D` si y solo si
`Σ(i∈A)v_i >= V`; la restricción de presupuesto también se conserva porque
`c_i=w_i` y `B=W`. Así, la respuesta de Mochila es sí si y solo si la respuesta
de ACELERACIÓN-DEC es sí. La construcción requiere tiempo polinomial en el
tamaño binario de la instancia. ACELERACIÓN-DEC pertenece a NP porque una
selección se verifica sumando costos y duraciones en tiempo polinomial. Como
Mochila 0/1 es NP-completo en su versión de decisión, la versión de decisión
de aceleración es NP-completa y el problema de optimización es NP-difícil.

La programación dinámica entregada es exacta, pero pseudo-polinomial: depende
del valor numérico `B`, no solo de la cantidad de bits usada para representarlo.

### 3.2 Auditoría: reducción desde Cobertura de Vértices

Para cumplir la reducción específica de G3, tomamos una instancia de
Cobertura de Vértices: un grafo `G=(V,E)` y un entero `k`. Construimos una
instancia de auditoría así:

1. Creamos una categoría de riesgo `e` por cada arista `e` de `G`.
2. Creamos una interacción `I_v` por cada vértice `v` de `G`.
3. La interacción `I_v` cubre exactamente las categorías correspondientes a
   las aristas incidentes en `v`.
4. Conservamos el mismo límite `k` sobre el número de interacciones.

Si `C` es una cobertura de vértices de tamaño a lo sumo `k`, entonces las
interacciones `{I_v : v en C}` cubren todas las categorías, porque cada arista
tiene al menos uno de sus extremos en `C`. En sentido contrario, si un conjunto
de a lo sumo `k` interacciones cubre todas las categorías, los vértices
correspondientes forman una cobertura de vértices: cada arista fue cubierta por
al menos uno de sus extremos. La transformación solo enumera vértices, aristas
y adyacencias, así que es polinomial. Por lo tanto, AUDITORÍA-DEC es NP-difícil.
Además pertenece a NP porque una selección de a lo sumo `k` interacciones es
un certificado verificable en tiempo polinomial; por tanto, AUDITORÍA-DEC es
NP-completo.

La formulación también es una instancia de Set Cover, por lo que se puede
aplicar la garantía del voraz: si `OPT` es el número mínimo de interacciones,
la solución tiene tamaño a lo sumo `H_d OPT`, donde `d` es la máxima cantidad
de riesgos cubierta por una interacción y `H_d <= H_r`.

## 4. Complejidad

### 4.1 Programación dinámica

Definimos `DP[i][b]` como la máxima reducción usando las primeras `i` etapas y
presupuesto disponible `b`.

```
DP[i][b] = DP[i-1][b]                                      si c_i > b
DP[i][b] = max(DP[i-1][b], DP[i-1][b-c_i] + d_i)            si c_i <= b
```

Hay `(n+1)(B+1)` celdas y cada una se calcula en tiempo constante. Por tanto:

- Tiempo: `T(n,B) = O(nB)`.
- Memoria de la tabla y traza: `O(nB)`.
- Reconstrucción de la solución: `O(n)`.

Si `B` se representa en `L` bits, puede ser tan grande como `2^L`; por eso
`O(nB)` no es polinomial en el tamaño binario de la entrada.

### 4.2 Voraz de auditoría

Cada elección toma una interacción distinta y cubre al menos un riesgo nuevo;
por tanto, se realizan como máximo `min(n,r)` elecciones. En cada iteración se
evalúan hasta `n` interacciones y cada cobertura marginal inspecciona hasta `r`
riesgos. El tiempo es `O(nr min(n,r))`, que en el peor caso se expresa como
`O(nr²)`. La representación densa de los conjuntos ocupa `O(nr)` bits; con
listas dispersas, el almacenamiento es proporcional a las incidencias `q`.

Para Set Cover, el algoritmo voraz tiene garantía `H_d`, donde
`H_d = 1 + 1/2 + ... + 1/d <= 1 + ln(d)`. Como `d <= r`, también
`H_d <= H_r`. Por tanto, si `OPT` es el número mínimo de interacciones, la
solución voraz tiene tamaño a lo sumo `H_d OPT`.
La garantía se atribuye a Johnson (1974) para la variante no ponderada y
Chvátal (1979) para la cobertura ponderada. La variante ponderada elige la
menor razón costo/riesgos nuevos y conserva la cota armónica en función del
tamaño máximo de un conjunto. Para aplicar el teorema ponderado se asumen
costos positivos; las interacciones de costo cero se pueden seleccionar primero
sin costo.

### 4.3 Comparación empírica

Para instancias pequeñas, `audit_optimal_cardinality` enumera todos los
subconjuntos y permite comparar el tamaño del resultado voraz con el óptimo.
El script `scripts/validate_greedy.py` reproduce esta comparación con casos
fijos, sin usar la enumeración como algoritmo para casos grandes.

## 5. Variantes implementadas

La variante ponderada por costo elige la interacción que minimiza:

`costo(interacción) / cantidad de riesgos nuevos cubiertos`.

La combinación simultánea de aceleración y auditoría usa un presupuesto único `B`:
primero calcula la cobertura ponderada de costo mínimo `a*` mediante programación
dinámica sobre máscaras de riesgos y luego ejecuta la mochila con el
presupuesto restante `B - a*`. Si `m` es el número de interacciones y `r` el número de
riesgos, la cobertura exacta usa `O(m 2^r)` tiempo y `O(m 2^r)` memoria en el
peor caso al conservar enlaces de reconstrucción; la tabla de costos tiene
`O(2^r)` estados. La mochila restante usa `O(n(B - a*))`.

Si en lugar de la cobertura óptima `a*` se utiliza el voraz ponderado, se obtiene
una solución factible cuyo costo de auditoría `a_voraz` cumple `a_voraz <= H(d) * a*`.
El exceso de costo `Δa = a_voraz - a*` reduce el presupuesto disponible para acelerar
a `B - a_voraz`. Como la última fila `DP[n][0..B]` de la tabla de programación
dinámica ya almacena la máxima reducción de tiempo para todo presupuesto posible,
la pérdida exacta de reducción debida al exceso del voraz es:

`ΔR = DP[n][B - a*] - DP[n][B - a_voraz]`.
La implementación conserva la última fila de la DP y reporta `ΔR` en la salida
de `combined_budget`. El experimento mide esta variante en cinco tamaños
(`n ∈ {8, 10, 12, 14, 16}`, `r = 6`) y compara el tiempo con
`O(m 2^r + nB)`; los datos y la gráfica están en
`resultados/exp_variante2_conjunto.csv` y
`resultados/graficas/variante2_tiempos.png`.

Para un DAG, `_critical_path` calcula la duración máxima y la ruta crítica
lexicográficamente menor en `O(n+m)`. **Deducción de `T(n, m) = O(n + m)`:**
1. Calcular los grados de entrada (`in_degree`) de los `n` nodos toma `O(n + m)`
   al recorrer cada nodo y cada arista una vez.
2. Kahn obtiene un orden topológico en `O(n + m)` usando una cola `deque`.
3. La programación dinámica de sufijos visita cada nodo y cada arista una vez,
   por lo que también cuesta `O(n + m)`.
4. La reconstrucción lexicográfica inspecciona las aristas salientes de los
   nodos de una sola ruta; en total recorre como máximo `m` aristas.
En suma, `T(n, m) = O(n + m)`. `critical_path_duration` devuelve la duración de
esa ruta.

El problema de decidir qué etapas acelerar en un DAG (compromiso tiempo-costo
discreto) es fuertemente NP-difícil (De et al., 1997), por lo que la DP
pseudo-polinomial no se extiende. `dag_exact` enumera subconjuntos en
`O(2^n(n+m))`, mientras `dag_greedy` recalcula la ruta crítica, considera
únicamente sus etapas y selecciona por mayor razón `d_i/c_i`, mayor `d_i` y
menor índice de entrada, con costo `O(n(n+m))`. Cuando hay rutas críticas de
igual duración, usa la lexicográficamente menor por nombre de etapa; la ruta
considerada se incluye en la traza.

## 6. Validación y mediciones

La carpeta `tests/` contiene pruebas automatizadas para:

- optimalidad y respeto del presupuesto;
- cobertura completa;
- detección de cobertura imposible;
- selección de la variante ponderada;
- verificación de factibilidad de la unión de riesgos;
- presupuesto conjunto de auditoría y aceleración;
- solución exacta y heurística para DAG;
- coincidencia entre el DAG exacto sobre una cadena y Mochila 0/1;
- comparación del voraz con el óptimo por fuerza bruta.

El script `scripts/validate_dag.py` reproduce el control obligatorio de G3 con
presupuesto `B = 4` y aristas `A -> B`, `A -> C`, `B -> C` y `C -> D`: la
heurística selecciona `{B}` y obtiene duración 35; el óptimo selecciona `{C}`
y obtiene duración 28. El JSON persistido en
`resultados/control_dag_g3.json` contiene entradas, selecciones, rutas críticas,
traza voraz, tiempos de ambas soluciones y el resultado de la comprobación.
El caso de control y el contraejemplo son datos fijos, sin aleatoriedad. El
mismo comando compara ambas estrategias en un contraejemplo adicional: con
presupuesto 6 y aristas `S0 -> S2` y `S1 -> S2`, la solución exacta selecciona
`S2` y obtiene duración 6, mientras la heurística selecciona `S0` y `S1` y
obtiene duración 10.

`scripts/run_experiments.py` ejecuta la validación experimental completa con
semillas fijas, genera los CSV en `resultados/` y las gráficas en
`resultados/graficas/` comparando el crecimiento medido contra el teórico:

1. **Parte 1 (`exp_parte1_dp.csv`, `parte1_dp_complejidad.png`):** para
   `n ∈ {20, 40, 80, 120, 160, 220}` con `B = 6n` (`n·B` entre `2.400` y
   `290.400`), el tiempo medido crece en conjunto de `0.0244 s` a `0.3484 s`, siguiendo
   linealmente la referencia teórica `O(n · B)`.
2. **Parte 2 (`exp_parte2_auditoria.csv`, `parte2_auditoria_complejidad.png`):**
   para `n ∈ {20, 40, 80, 120, 160, 220}` y `r = n/2`, el tiempo del voraz
   no ponderado (`0.00016 s` a `0.00472 s`) y ponderado (`0.00017 s` a
   `0.00873 s`) crece en conjunto con la referencia `O(n · r · min(n, r))`.
3. **Variante 2 (`exp_variante2_conjunto.csv`, `variante2_presupuesto_conjunto.png`):**
   en cinco instancias sintéticas se observa que cuando el voraz iguala a `a*`
   no hay pérdida (`ΔR = 0`), mientras que en la instancia 3 (`n = 12, B = 53`),
   el exceso `a_voraz - a* = 17 - 13 = 4` produce una pérdida de `ΔR = 3`
   unidades de reducción (`73` vs `70`). El tiempo de esta variante se mide en
   los mismos cinco tamaños y se compara con `O(m 2^r + nB)` en
   `variante2_tiempos.png`.
4. **Variante 3 (`exp_variante3_dag.csv`, `variante3_dag_tiempos.png`):**
   para `n ∈ {4, 6, 8, 10, 12, 14}`, se midieron la ruta crítica (`O(n+m)`),
   `dag_exact` (`O(2^n(n+m))`) y `dag_greedy` (`O(n(n+m))`). La tabla registra
   sus operaciones teóricas (`n+m`, `2^n(n+m)` y `n(n+m)`) y el gráfico compara
   los tiempos medidos con referencias teóricas escaladas al último punto. En
   esta ejecución, la ruta crítica tomó entre `0.000021 s` y `0.000049 s`,
   `dag_exact` entre `0.000147 s` y `0.189171 s`, y `dag_greedy` entre
   `0.000091 s` y `0.000624 s`. Los tiempos muy pequeños presentan ruido de
   medición; la comparación es empírica y no reemplaza las cotas asintóticas.
   La brecha de calidad fue `4` unidades en `n = 12`.

## 7. Evidencia reproducible

El caso de ejemplo suministrado para el grupo está en
`entrada_G3_mochila_20_nodos.json`. Su ejecución produce:

- 20 etapas y 12 categorías de riesgo;
- presupuesto de aceleración `B = 72`;
- presupuesto conjunto `B = 100`;
- aceleración seleccionada: `E02, E03, E04, E06, E08, E12`;
- costo de aceleración `72`, reducción `55` y duración `446`;
- auditoría voraz de costo `24`, cubriendo las 12 categorías;
- auditoría ponderada de costo `25`, cubriendo las 12 categorías;
- solución conjunta de costo total `100`, reducción `58` y duración `443`;
- solución DAG exacta y heurística de duración `446`.

La tabla legible está en
`resultados/entrada_G3_mochila_20_nodos_resumen.md` y la traza completa en
`resultados/entrada_G3_mochila_20_nodos.json`.

### 7.1 Tabla resumen para la entrega

| Sección | Seleccionados | Costo | Reducción | Duración | Factible | Pérdida vs. voraz |
|---|---|---:|---:|---:|:---:|---:|
| Aceleración | E02, E03, E04, E06, E08, E12 | 72 | 55 | 446 | Sí | — |
| Auditoría voraz | E18_completa, E19_completa, E20_completa, E01_parcial | 24 | — | — | Sí | — |
| Auditoría ponderada | E01_parcial, E12_completa, E13_completa, E18_parcial, E11_completa | 25 | — | — | Sí | — |
| Presupuesto conjunto | Auditoría: E07_completa, E17_completa, E18_completa, E19_parcial; aceleración: E03, E04, E06, E08, E12, E16 | 100 | 58 | 443 | Sí | 1 |

El tiempo medido en la ejecución guardada fue `0.013909` segundos. La traza de
la aceleración independiente contiene 1.460 celdas (`20 × 73`); la salida
también guarda la traza de la aceleración con presupuesto sobrante en la
sección conjunta. El cronómetro de
`run_case.py` usa `time.perf_counter()` y mide las llamadas a aceleración,
auditoría voraz, auditoría ponderada y presupuesto conjunto. Excluye la lectura
y normalización del archivo, la serialización JSON y los cálculos DAG. El tiempo
depende del equipo y de la ejecución; no se interpreta como una cota teórica.
La traza completa se entrega en el
repositorio porque ocuparía muchas páginas en el informe PDF.
La salida actual también conserva `dp_last_row`, `greedy_audit_cost` y
`loss_vs_greedy`: para este ejemplo la cobertura ponderada óptima cuesta `24`,
la voraz cuesta `25`, y la reducción máxima de aceleración pierde `1` unidad
con la cobertura voraz. La evidencia JSON del caso de ejemplo informa una
duración DAG de `446` tanto para la solución exacta como para la heurística.

Los datos privados de la profesora no se distribuyen en el repositorio. El
adaptador puede procesar entradas de evaluación que respeten el contrato del
manual; la evidencia de este informe corresponde al caso de ejemplo citado
arriba.

## 8. Referencias

- Chvátal, V. (1979). “A greedy heuristic for the set-covering problem”.
  *Mathematics of Operations Research*, 4(3), 233–235.
  https://doi.org/10.1287/moor.4.3.233
- De, P., Dunne, E. J., Ghosh, J. B., & Wells, C. E. (1997). “Complexity of the
  discrete time-cost tradeoff problem for project networks”. *Operations
  Research*, 45(2), 302–306. https://doi.org/10.1287/opre.45.2.302
- Johnson, D. S. (1974). “Approximation algorithms for combinatorial problems”.
  *Journal of Computer and System Sciences*, 9(3), 256–278.
  https://doi.org/10.1016/S0022-0000(74)80044-9
