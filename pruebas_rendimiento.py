import osmnx as ox
import random
import time
import csv
from dijkstra import dijkstra
from astar import astar, astar_bidireccional

# 1. Cargar el grafo local
ruta_archivo = "lima_metropolitana.graphml"
print("Cargando el grafo de Lima...")
G = ox.load_graphml(filepath=ruta_archivo)
nodos_lista = list(G.nodes)
print(f"Grafo listo con {len(nodos_lista)} nodos.")

# 2. Configurar el experimento
CANTIDAD_PRUEBAS = 100
resultados = []

print(f"\nIniciando prueba masiva de {CANTIDAD_PRUEBAS} rutas aleatorias...")

id_prueba = 1
while len(resultados) < CANTIDAD_PRUEBAS:
    # Elegir origen y destino al azar
    origen  = random.choice(nodos_lista)
    destino = random.choice(nodos_lista)

    # Evitar que sean el mismo nodo
    if origen == destino:
        continue

    try:
        # ── DIJKSTRA ─────────────────────────────────────────────────────────
        inicio_t = time.perf_counter()
        camino_d, dist_d, expl_d = dijkstra(G, origen, destino)
        tiempo_d = (time.perf_counter() - inicio_t) * 1000

        # Si Dijkstra no encuentra camino (nodos desconectados), saltamos
        if dist_d == float('inf') or len(camino_d) == 0:
            continue

        # ── A* CLÁSICO ────────────────────────────────────────────────────────
        inicio_t = time.perf_counter()
        camino_a, dist_a, expl_a = astar(G, origen, destino)
        tiempo_a = (time.perf_counter() - inicio_t) * 1000

        # ── A* BIDIRECCIONAL ──────────────────────────────────────────────────
        inicio_t = time.perf_counter()
        camino_b, dist_b, expl_b = astar_bidireccional(G, origen, destino)
        tiempo_b = (time.perf_counter() - inicio_t) * 1000

        # Guardar datos de la prueba exitosa
        resultados.append({
            'ID_Prueba'            : id_prueba,
            'Origen'               : origen,
            'Destino'              : destino,
            'Distancia_Metros'     : round(dist_d, 2),
            'Nodos_En_Ruta'        : len(camino_d),
            # Dijkstra
            'Dijkstra_Tiempo_ms'   : round(tiempo_d, 4),
            'Dijkstra_Explorados'  : expl_d,
            # A* clásico
            'AStar_Tiempo_ms'      : round(tiempo_a, 4),
            'AStar_Explorados'     : expl_a,
            # A* bidireccional
            'AStarBidir_Tiempo_ms' : round(tiempo_b, 4),
            'AStarBidir_Explorados': expl_b,
            # Distancia encontrada por bidir (para validar que coincide)
            'Bidir_Dist_Metros'    : round(dist_b, 2),
        })

        if id_prueba % 10 == 0:
            print(f"  Progreso: {id_prueba}/{CANTIDAD_PRUEBAS} rutas procesadas...")

        id_prueba += 1

    except Exception:
        # Si ocurre algún error con un par de nodos específicos, se ignora
        continue

# 3. Exportar a CSV
nombre_csv = "resultados_rendimiento_lima.csv"
campos = [
    'ID_Prueba', 'Origen', 'Destino', 'Distancia_Metros', 'Nodos_En_Ruta',
    'Dijkstra_Tiempo_ms',    'Dijkstra_Explorados',
    'AStar_Tiempo_ms',       'AStar_Explorados',
    'AStarBidir_Tiempo_ms',  'AStarBidir_Explorados',
    'Bidir_Dist_Metros',
]

with open(nombre_csv, mode='w', newline='', encoding='utf-8') as archivo_csv:
    escritor = csv.DictWriter(archivo_csv, fieldnames=campos)
    escritor.writeheader()
    escritor.writerows(resultados)

# 4. Resumen en consola
print(f"\n{'=' * 55}")
print(f"  EXPERIMENTO COMPLETADO — {CANTIDAD_PRUEBAS} rutas")
print(f"{'=' * 55}")

avg = lambda key: sum(r[key] for r in resultados) / len(resultados)

print(f"\n  {'Métrica':<28} {'Dijkstra':>9} {'A*':>9} {'A* Bidir':>10}")
print(f"  {'-' * 58}")
print(f"  {'Nodos explorados (prom.)':<28} "
      f"{avg('Dijkstra_Explorados'):>9.1f} "
      f"{avg('AStar_Explorados'):>9.1f} "
      f"{avg('AStarBidir_Explorados'):>10.1f}")
print(f"  {'Tiempo promedio (ms)':<28} "
      f"{avg('Dijkstra_Tiempo_ms'):>9.3f} "
      f"{avg('AStar_Tiempo_ms'):>9.3f} "
      f"{avg('AStarBidir_Tiempo_ms'):>10.3f}")
print(f"\n  Datos guardados en: {nombre_csv}")
print(f"{'=' * 55}")