import heapq


def dijkstra(G, nodo_origen, nodo_destino):
    distancias = {nodo: float('inf') for nodo in G.nodes}
    distancias[nodo_origen] = 0
    padres = {nodo: None for nodo in G.nodes}
    cola_prioridad = [(0, nodo_origen)]
    nodos_explorados = 0

    while cola_prioridad:
        distancia_actual, nodo_actual = heapq.heappop(cola_prioridad)
        nodos_explorados += 1

        if nodo_actual == nodo_destino:
            break

        if distancia_actual > distancias[nodo_actual]:
            continue

        for vecino, aristas_dict in G[nodo_actual].items():
            peso_calle = min(datos.get('length', float('inf')) for datos in aristas_dict.values())
            nueva_distancia = distancia_actual + peso_calle

            if nueva_distancia < distancias[vecino]:
                distancias[vecino] = nueva_distancia
                padres[vecino] = nodo_actual
                heapq.heappush(cola_prioridad, (nueva_distancia, vecino))

    camino = []
    nodo_aux = nodo_destino
    if distancias[nodo_destino] != float('inf'):
        while nodo_aux is not None:
            camino.insert(0, nodo_aux)
            nodo_aux = padres[nodo_aux]

    return camino, distancias[nodo_destino], nodos_explorados