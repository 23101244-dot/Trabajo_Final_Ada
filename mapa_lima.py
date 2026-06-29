import osmnx as ox
import matplotlib.pyplot as plt
from dijkstra import dijkstra
from astar import astar, astar_bidireccional

# 1. Cargar el grafo desde el archivo local
ruta_archivo = "lima_metropolitana.graphml"
print("Cargando el grafo de Lima desde el archivo local...")
G = ox.load_graphml(filepath=ruta_archivo)
print("¡Grafo de Lima cargado con éxito!")

# =====================================================================
# CONFIGURACIÓN DIRECTA CON COORDENADAS (Latitud, Longitud)
# =====================================================================

coord_origen  = (-12.1008704, -76.9685229)
coord_destino = (-12.105663,  -76.9606508)

print(f"\nCoordenadas origen: {coord_origen}")
print(f"Coordenadas destino: {coord_destino}")

# Convertir coordenadas a los IDs de las esquinas más cercanas
origen  = ox.nearest_nodes(G, X=coord_origen[1],  Y=coord_origen[0])
destino = ox.nearest_nodes(G, X=coord_destino[1], Y=coord_destino[0])

print(f"IDs asignados -> Origen: {origen} | Destino: {destino}")

# 3. Ejecutar Dijkstra
print("\n[1/3] Ejecutando Dijkstra básico...")
camino_d, dist_d, expl_d = dijkstra(G, origen, destino)

# 4. Ejecutar A* clásico
print("[2/3] Ejecutando Búsqueda Heurística A*...")
camino_a, dist_a, expl_a = astar(G, origen, destino)

# 5. Ejecutar A* Bidireccional
print("[3/3] Ejecutando A* Bidireccional...")
camino_b, dist_b, expl_b = astar_bidireccional(G, origen, destino)

# --- COMPARATIVA DE RENDIMIENTO ---
print("\n=============================================")
print("          COMPARATIVA DE RENDIMIENTO         ")
print("=============================================")
print(f"{'Métrica':<25} | {'Dijkstra':>10} | {'A*':>10} | {'A* Bidir':>10}")
print(f"{'-'*25}-|{'-'*12}|{'-'*12}|{'-'*12}")
print(f"{'Distancia Total (m)':<25} | {dist_d:>10.2f} | {dist_a:>10.2f} | {dist_b:>10.2f}")
print(f"{'Nodos en la Ruta':<25} | {len(camino_d):>10} | {len(camino_a):>10} | {len(camino_b):>10}")
print(f"{'Nodos Explorados':<25} | {expl_d:>10} | {expl_a:>10} | {expl_b:>10}")
print("=============================================")

# --- VISUALIZACIÓN GRÁFICA ---
print("\nGenerando el mapa visual de la ruta... Por favor espera.")

fig, ax = ox.plot_graph_route(
    G,
    camino_b,
    route_color="red",
    route_linewidth=4,
    node_size=0,
    edge_color="#999999",
    edge_linewidth=0.5,
    show=False,
    close=False
)

ax.set_title("Ruta Óptima Calculada por Coordenadas (A* Bidireccional)", fontsize=14, color="white")

print("¡Listo! Cerrar la ventana del mapa para finalizar el programa.")
plt.show()