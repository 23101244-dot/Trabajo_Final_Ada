import osmnx as ox
import folium
from astar import astar

# 1. Cargar el grafo de Lima
ruta_archivo = "lima_metropolitana.graphml"
print("Cargando el mapa de Lima para la interfaz...")
G = ox.load_graphml(filepath=ruta_archivo)
print("¡Mapa cargado con éxito!")

# =====================================================================
# INTERFAZ MANUAL: ESCRIBE AQUÍ LOS LUGARES DE LIMA QUE DESEES PROBAR
# (Se recomienda añadir ", Lima" al final para asegurar que busque bien)
# =====================================================================
lugar_origen = "Embajada de Estados Unidos, Lima"
lugar_destino = "Universidad Esan, Lima"

try:
    print(f"\nBuscando coordenadas para: '{lugar_origen}'...")
    coords_origen = ox.geocode(lugar_origen)  # Devuelve (lat, lon)

    print(f"Buscando coordenadas para: '{lugar_destino}'...")
    coords_destino = ox.geocode(lugar_destino)  # Devuelve (lat, lon)

    print(f"-> Origen encontrado en: {coords_origen}")
    print(f"-> Destino encontrado en: {coords_destino}")

    # 2. Encontrar las intersecciones más cercanas en el grafo vial
    print("\nAsignando las esquinas más cercanas en el mapa vial...")
    nodo_origen = ox.nearest_nodes(G, X=coords_origen[1], Y=coords_origen[0])
    nodo_destino = ox.nearest_nodes(G, X=coords_destino[1], Y=coords_destino[0])

    # 3. Calcular la ruta óptima usando tu algoritmo A*
    print("Calculando la ruta óptima con A*...")
    camino, distancia_metros, explorados = astar(G, nodo_origen, nodo_destino)

    distancia_km = distancia_metros / 1000
    nodos_en_ruta = len(camino)

    print("\n--- RESULTADOS EN CONSOLA ---")
    print(f"Distancia: {distancia_km:.2f} km")
    print(f"Intersecciones en ruta: {nodos_en_ruta}")

    # 4. CREAR EL MAPA INTERACTIVO CON FOLIUM
    # Centramos la cámara en el punto de partida
    mapa_interactivo = folium.Map(location=coords_origen, zoom_start=13)

    # Extraer las coordenadas de la ruta para dibujarla
    puntos_ruta = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino]

    # Crear una etiqueta de texto llamativa con la información obtenida
    texto_popup = f"""
    <b>Información de Ruta:</b><br>
    Distancia Total: {distancia_km:.2f} km<br>
    Nodos en la Ruta: {nodos_en_ruta}
    """

    # Dibujar la línea de la ruta en color azul brillante
    folium.PolyLine(
        locations=puntos_ruta,
        color="blue",
        weight=6,
        opacity=0.8,
        popup=folium.Popup(texto_popup, max_width=300)  # Se ve la info al hacerle clic a la línea
    ).add_to(mapa_interactivo)

    # Añadir las chinchetas de inicio y fin con sus datos correspondientes
    folium.Marker(
        location=coords_origen,
        popup=f"<b>INICIO:</b> {lugar_origen}",
        icon=folium.Icon(color="green", icon="play")
    ).add_to(mapa_interactivo)

    folium.Marker(
        location=coords_destino,
        popup=f"<b>FIN:</b> {lugar_destino}<br><br><b>Métricas:</b><br>{distancia_km:.2f} km<br>{nodos_en_ruta} nodos",
        icon=folium.Icon(color="red", icon="stop")
    ).add_to(mapa_interactivo)

    # 5. Guardar el mapa resultante
    nombre_html = "demo_ruta_lima.html"
    mapa_interactivo.save(nombre_html)

    print(f"\n¡Mapa interactivo actualizado con éxito!")
    print(f"Vuelve a abrir o refresca '{nombre_html}' en tu navegador para ver la nueva ruta.")

except Exception as e:
    print(f"\nError al procesar la ruta: {e}")
    print("Asegúrate de escribir nombres de lugares reales o estar conectado a internet para la geocodificación.")