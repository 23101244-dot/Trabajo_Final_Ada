import heapq
import math


# ══════════════════════════════════════════════════════════════════════════════
#  HEURÍSTICA COMPARTIDA
# ══════════════════════════════════════════════════════════════════════════════

def calcular_heuristica(G, nodo_actual, nodo_destino):
    """
    Heurística admisible: Distancia Haversine (línea recta sobre la Tierra).
    Usa coordenadas lat (y) / lon (x) del grafo OSMnx.
    """
    nd = G.nodes[nodo_actual]
    dd = G.nodes[nodo_destino]

    lat1, lon1 = nd['y'], nd['x']
    lat2, lon2 = dd['y'], dd['x']

    phi1, phi2   = math.radians(lat1), math.radians(lat2)
    delta_phi    = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return 6_371_000.0 * c


# ══════════════════════════════════════════════════════════════════════════════
#  A* UNIDIRECCIONAL (mejorado)
# ══════════════════════════════════════════════════════════════════════════════

def astar(G, nodo_origen, nodo_destino, epsilon=1.0):
    """
    A* con:
      - Closed set  → no reprocesa nodos ya resueltos
      - Lazy deletion → descarta entradas obsoletas del heap en O(1)
      - Weighted A* → epsilon > 1.0 explora menos nodos (ligeramente subóptimo)

    Parámetros
    ----------
    epsilon : float
        1.0  → A* clásico (óptimo garantizado)
        1.2  → ~30-40 % menos nodos, ruta ≤ 20 % peor en la práctica
    """
    cache_h  = {}

    def h(nodo):
        if nodo not in cache_h:
            cache_h[nodo] = calcular_heuristica(G, nodo, nodo_destino)
        return cache_h[nodo]

    g_scores = {nodo_origen: 0.0}
    padres   = {nodo_origen: None}
    cerrados = set()

    cola = [(epsilon * h(nodo_origen), 0.0, nodo_origen)]
    nodos_explorados = 0

    while cola:
        f_actual, g_emp, nodo_actual = heapq.heappop(cola)

        if nodo_actual in cerrados:
            continue
        if g_emp > g_scores.get(nodo_actual, float('inf')):
            continue

        cerrados.add(nodo_actual)
        nodos_explorados += 1

        if nodo_actual == nodo_destino:
            break

        g_actual = g_scores[nodo_actual]

        for vecino, aristas_dict in G[nodo_actual].items():
            if vecino in cerrados:
                continue

            peso = min(d.get('length', float('inf')) for d in aristas_dict.values())
            tent_g = g_actual + peso

            if tent_g < g_scores.get(vecino, float('inf')):
                g_scores[vecino] = tent_g
                padres[vecino]   = nodo_actual
                f_score = tent_g + epsilon * h(vecino)
                heapq.heappush(cola, (f_score, tent_g, vecino))

    # ── Reconstrucción ───────────────────────────────────────────────────────
    distancia = g_scores.get(nodo_destino, float('inf'))
    camino = []
    if distancia != float('inf'):
        nodo = nodo_destino
        while nodo is not None:
            camino.append(nodo)
            nodo = padres[nodo]
        camino.reverse()

    return camino, distancia, nodos_explorados


# ══════════════════════════════════════════════════════════════════════════════
#  A* BIDIRECCIONAL
# ══════════════════════════════════════════════════════════════════════════════

def astar_bidireccional(G, nodo_origen, nodo_destino, epsilon=1.0):
    """
    Bidirectional A*:
      - Búsqueda FORWARD  (origen  → destino)
      - Búsqueda BACKWARD (destino → origen)
      - Se alternan expansiones; se detiene cuando las dos fronteras se tocan
        y la suma de sus f-mínimos supera el mejor camino encontrado.

    Ventaja teórica: explora ~√N nodos en lugar de N.
    En grafos de ciudad (Lima) suele reducir los nodos explorados un 40-60 %.

    Devuelve
    --------
    camino          : list[int]   nodos de origen a destino
    distancia       : float       metros totales
    nodos_explorados: int         cerrados_fwd + cerrados_bwd
    """

    if nodo_origen == nodo_destino:
        return [nodo_origen], 0.0, 1

    # ── Caché de heurísticas (separado para cada dirección) ──────────────────
    cache_fwd = {}
    cache_bwd = {}

    def h_fwd(n):
        if n not in cache_fwd:
            cache_fwd[n] = calcular_heuristica(G, n, nodo_destino)
        return cache_fwd[n]

    def h_bwd(n):
        if n not in cache_bwd:
            cache_bwd[n] = calcular_heuristica(G, n, nodo_origen)
        return cache_bwd[n]

    # ── Estructuras forward ───────────────────────────────────────────────────
    g_fwd     = {nodo_origen:  0.0}
    padres_fwd = {nodo_origen: None}
    cerrados_fwd = set()
    cola_fwd  = [(epsilon * h_fwd(nodo_origen), 0.0, nodo_origen)]

    # ── Estructuras backward ──────────────────────────────────────────────────
    g_bwd      = {nodo_destino: 0.0}
    padres_bwd = {nodo_destino: None}
    cerrados_bwd = set()
    cola_bwd   = [(epsilon * h_bwd(nodo_destino), 0.0, nodo_destino)]

    mejor_costo   = float('inf')
    nodo_encuentro = None

    # ── Función de expansión genérica ─────────────────────────────────────────
    def expandir(cola, g_mine, cerrados_mine, g_otro, padres_mine, h_fn):
        """
        Saca el nodo de menor f del heap y expande sus vecinos.
        Detecta colisiones con el lado opuesto y actualiza mejor_costo.
        """
        nonlocal mejor_costo, nodo_encuentro

        if not cola:
            return

        f, g_emp, nodo = heapq.heappop(cola)

        # Lazy deletion
        if nodo in cerrados_mine:
            return
        if g_emp > g_mine.get(nodo, float('inf')):
            return

        cerrados_mine.add(nodo)

        # ¿Este nodo ya fue cerrado por el otro lado? → posible camino completo
        if nodo in g_otro:
            costo_candidato = g_mine[nodo] + g_otro[nodo]
            if costo_candidato < mejor_costo:
                mejor_costo    = costo_candidato
                nodo_encuentro = nodo

        g_actual = g_mine[nodo]

        for vecino, aristas_dict in G[nodo].items():
            if vecino in cerrados_mine:
                continue

            peso   = min(d.get('length', float('inf')) for d in aristas_dict.values())
            tent_g = g_actual + peso

            if tent_g < g_mine.get(vecino, float('inf')):
                g_mine[vecino]   = tent_g
                padres_mine[vecino] = nodo

                # ¿El vecino ya fue visto por el otro lado?
                if vecino in g_otro:
                    costo_candidato = tent_g + g_otro[vecino]
                    if costo_candidato < mejor_costo:
                        mejor_costo    = costo_candidato
                        nodo_encuentro = vecino

                f_score = tent_g + epsilon * h_fn(vecino)
                heapq.heappush(cola, (f_score, tent_g, vecino))

    # ── Bucle principal ───────────────────────────────────────────────────────
    while cola_fwd or cola_bwd:

        # Condición de parada: si los frentes mínimos ya superan el mejor camino
        f_min_fwd = cola_fwd[0][0]  if cola_fwd  else float('inf')
        f_min_bwd = cola_bwd[0][0]  if cola_bwd  else float('inf')

        if f_min_fwd + f_min_bwd >= mejor_costo:
            break

        # Expandir el lado con menor f-mínimo (estrategia de balance)
        if f_min_fwd <= f_min_bwd:
            expandir(cola_fwd,  g_fwd,  cerrados_fwd,  g_bwd, padres_fwd,  h_fwd)
        else:
            expandir(cola_bwd,  g_bwd,  cerrados_bwd,  g_fwd, padres_bwd,  h_bwd)

    # ── Reconstrucción del camino ─────────────────────────────────────────────
    camino = []
    if nodo_encuentro is not None and mejor_costo != float('inf'):
        # Tramo forward: origen → nodo_encuentro
        tramo_fwd = []
        nodo = nodo_encuentro
        while nodo is not None:
            tramo_fwd.append(nodo)
            nodo = padres_fwd.get(nodo)
        tramo_fwd.reverse()

        # Tramo backward: nodo_encuentro → destino
        tramo_bwd = []
        nodo = padres_bwd.get(nodo_encuentro)   # evitamos duplicar nodo_encuentro
        while nodo is not None:
            tramo_bwd.append(nodo)
            nodo = padres_bwd.get(nodo)

        camino = tramo_fwd + tramo_bwd

    nodos_explorados = len(cerrados_fwd) + len(cerrados_bwd)
    return camino, mejor_costo, nodos_explorados