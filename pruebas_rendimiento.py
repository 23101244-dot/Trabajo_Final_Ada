import osmnx as ox
import random
import time
import csv
from dijkstra import dijkstra
from astar import astar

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
    origen = random.choice(nodos_lista)
    destino = random.choice(nodos_lista)

    # Evitar que sean el mismo nodo
    if origen == destino:
        continue

    try:
        # --- MEDICIÓN DIJKSTRA ---
        inicio_t = time.perf_counter()
        camino_d, dist_d, expl_d = dijkstra(G, origen, destino)
        fin_t = time.perf_counter()
        tiempo_d = (fin_t - inicio_t) * 1000  # Convertir a milisegundos

        # Si Dijkstra no encuentra camino (nodos desconectados), saltamos esta prueba
        if dist_d == float('inf') or len(camino_d) == 0:
            continue

        # --- MEDICIÓN A* ---
        inicio_t = time.perf_counter()
        camino_a, dist_a, expl_a = astar(G, origen, destino)
        fin_t = time.perf_counter()
        tiempo_a = (fin_t - inicio_t) * 1000  # Convertir a milisegundos

        # Guardar datos de la prueba exitosa
        resultados.append({
            'ID_Prueba': id_prueba,
            'Origen': origen,
            'Destino': destino,
            'Distancia_Metros': round(dist_d, 2),
            'Nodos_En_Ruta': len(camino_d),
            'Dijkstra_Tiempo_ms': round(tiempo_d, 4),
            'Dijkstra_Explorados': expl_d,
            'AStar_Tiempo_ms': round(tiempo_a, 4),
            'AStar_Explorados': expl_a
        })

        if id_prueba % 10 == 0:
            print(f"Progreso: {id_prueba}/{CANTIDAD_PRUEBAS} rutas procesadas...")

        id_prueba += 1

    except Exception:
        # Si ocurre algún error con un par de nodos específicos, se ignora y se sigue
        continue

# 3. Exportar los resultados a un archivo CSV para Excel/jamovi
nombre_csv = "resultados_rendimiento_lima.csv"
campos = ['ID_Prueba', 'Origen', 'Destino', 'Distancia_Metros', 'Nodos_En_Ruta',
          'Dijkstra_Tiempo_ms', 'Dijkstra_Explorados', 'AStar_Tiempo_ms', 'AStar_Explorados']

with open(nombre_csv, mode='w', newline='', encoding='utf-8') as archivo_csv:
    escritor = csv.DictWriter(archivo_csv, fieldnames=campos)
    escritor.writeheader()
    escritor.writerows(resultados)

print(f"\n¡Experimento completado con éxito!")
print(f"Los datos analíticos se han guardado en: {nombre_csv}")