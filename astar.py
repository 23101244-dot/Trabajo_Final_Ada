import heapq
import math


def calcular_heuristica(G, nodo_actual, nodo_destino):
    """
    Heurística admisible: Distancia Haversine (en línea recta sobre la esfera terrestre)
    utilizando las coordenadas de latitud (y) y longitud (x) de los nodos.
    """
    # Extraer coordenadas geográficas de los nodos desde el grafo de OSMnx
    node_actual_data = G.nodes[nodo_actual]
    node_destino_data = G.nodes[nodo_destino]

    lat1, lon1 = node_actual_data['y'], node_actual_data['x']
    lat2, lon2 = node_destino_data['y'], node_destino_data['x']

    # Conversión a radianes
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    # Fórmula de Haversine
    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # Radio de la Tierra en metros (aprox. 6,371,000 metros)
    radio_tierra = 6371000.0
    return radio_tierra * c


def astar(G, nodo_origen, nodo_destino):
    """
    Implementación del algoritmo A* utilizando un heap binario.
    """
    # Distancia real acumulada g(n) desde el origen
    g_scores = {nodo: float('inf') for nodo in G.nodes}
    g_scores[nodo_origen] = 0

    # Historial de padres para reconstruir la ruta
    padres = {nodo: None for nodo in G.nodes}

    # Cola de prioridad (heap binario): guarda tuplas (f_score, nodo_actual)
    # f(n) = g(n) + h(n)
    h_inicial = calcular_heuristica(G, nodo_origen, nodo_destino)
    cola_prioridad = [(h_inicial, nodo_origen)]

    nodos_explorados = 0

    while cola_prioridad:
        f_actual, nodo_actual = heapq.heappop(cola_prioridad)
        nodos_explorados += 1

        if nodo_actual == nodo_destino:
            break

        # Si la distancia g registrada es menor que este camino, lo ignoramos
        if g_scores[nodo_actual] == float('inf'):
            continue

        for vecino, aristas_dict in G[nodo_actual].items():
            # Obtener el peso mínimo de la calle (longitud en metros)
            peso_calle = min(datos.get('length', float('inf')) for datos in aristas_dict.values())

            # g(vecino) potencial
            tentative_g = g_scores[nodo_actual] + peso_calle

            if tentative_g < g_scores[vecino]:
                g_scores[vecino] = tentative_g
                padres[vecino] = nodo_actual

                # Calcular f(n) = g(n) + h(n)
                h_score = calcular_heuristica(G, vecino, nodo_destino)
                f_score = tentative_g + h_score

                heapq.heappush(cola_prioridad, (f_score, vecino))

    # Reconstrucción de la ruta
    camino = []
    nodo_aux = nodo_destino
    if g_scores[nodo_destino] != float('inf'):
        while nodo_aux is not None:
            camino.insert(0, nodo_aux)
            nodo_aux = padres[nodo_aux]

    return camino, g_scores[nodo_destino], nodos_explorados