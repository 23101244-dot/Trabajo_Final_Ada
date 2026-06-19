import osmnx as ox
import matplotlib.pyplot as plt
from dijkstra import dijkstra
from astar import astar

# 1. Cargar el grafo desde el archivo local
ruta_archivo = "lima_metropolitana.graphml"
print("Cargando el grafo de Lima desde el archivo local...")
G = ox.load_graphml(filepath=ruta_archivo)
print("¡Grafo de Lima cargado con éxito!")

# =====================================================================
# CONFIGURACIÓN DIRECTA CON COORDENADAS (Latitud, Longitud)
# =====================================================================

coord_origen = (-12.1008704, -76.9685229)
coord_destino = (-12.105663, -76.9606508)

print(f"\nCoordenadas origen: {coord_origen}")
print(f"Coordenadas destino: {coord_destino}")

# Convertir coordenadas a los IDs de las esquinas más cercanas
origen = ox.nearest_nodes(G, X=coord_origen[1], Y=coord_origen[0])
destino = ox.nearest_nodes(G, X=coord_destino[1], Y=coord_destino[0])
# =====================================================================

print(f"IDs asignados -> Origen: {origen} | Destino: {destino}")

# 3. Ejecutar Dijkstra
print("\n[1/2] Ejecutando Dijkstra básico...")
camino_d, dist_d, expl_d = dijkstra(G, origen, destino)

# 4. Ejecutar A*
print("[2/2] Ejecutando Búsqueda Heurística A*...")
camino_a, dist_a, expl_a = astar(G, origen, destino)

# --- COMPARATIVA DE RENDIMIENTO ---
print("\n=============================================")
print("          COMPARATIVA DE RENDIMIENTO         ")
print("=============================================")
print(f"Métrica               | Dijkstra   | A* ")
print(f"----------------------|------------|-----------")
print(f"Distancia Total (m)   | {dist_d:.2f}   | {dist_a:.2f}")
print(f"Nodos en la Ruta      | {len(camino_d)}        | {len(camino_a)}")
print(f"Nodos Explorados      | {expl_d}        | {expl_a}")
print("=============================================")

# --- VISUALIZACIÓN GRÁFICA ---
print("\nGenerando el mapa visual de la ruta... Por favor espera.")

fig, ax = ox.plot_graph_route(
    G,
    camino_a,
    route_color="red",
    route_linewidth=4,
    node_size=0,
    edge_color="#999999",
    edge_linewidth=0.5,
    show=False,
    close=False
)

ax.set_title("Ruta Óptima Calculada por Coordenadas (A*)", fontsize=14, color="white")

print("¡Listo! Cerrar la ventana del mapa para finalizar el programa.")
plt.show()