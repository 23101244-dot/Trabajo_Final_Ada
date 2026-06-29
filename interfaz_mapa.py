import osmnx as ox
import folium
from astar import astar, astar_bidireccional

# 1. Cargar el grafo de Lima
ruta_archivo = "lima_metropolitana.graphml"
print("Cargando el mapa de Lima para la interfaz...")
G = ox.load_graphml(filepath=ruta_archivo)
print("¡Mapa cargado con éxito!")

# =====================================================================
# INTERFAZ MANUAL: ESCRIBE AQUÍ LOS LUGARES DE LIMA QUE DESEES PROBAR
# (Se recomienda añadir ", Lima" al final para asegurar que busque bien)
# =====================================================================
lugar_origen  = "Aeropuerto Jorge Chavez, Lima"
lugar_destino = "Universidad Esan, Lima"

try:
    print(f"\nBuscando coordenadas para: '{lugar_origen}'...")
    coords_origen  = ox.geocode(lugar_origen)

    print(f"Buscando coordenadas para: '{lugar_destino}'...")
    coords_destino = ox.geocode(lugar_destino)

    print(f"-> Origen encontrado en: {coords_origen}")
    print(f"-> Destino encontrado en: {coords_destino}")

    # 2. Encontrar las intersecciones más cercanas en el grafo vial
    print("\nAsignando las esquinas más cercanas en el mapa vial...")
    nodo_origen  = ox.nearest_nodes(G, X=coords_origen[1],  Y=coords_origen[0])
    nodo_destino = ox.nearest_nodes(G, X=coords_destino[1], Y=coords_destino[0])

    # 3. Calcular rutas con ambos algoritmos
    print("Calculando ruta con A* clásico...")
    camino_a, dist_a, expl_a = astar(G, nodo_origen, nodo_destino)

    print("Calculando ruta con A* Bidireccional...")
    camino_b, dist_b, expl_b = astar_bidireccional(G, nodo_origen, nodo_destino)

    # 4. Resultados en consola
    print("\n=============================================")
    print("          COMPARATIVA DE RENDIMIENTO         ")
    print("=============================================")
    print(f"{'Métrica':<25} | {'A* Clásico':>12} | {'A* Bidir':>12}")
    print(f"{'-'*25}-|{'-'*14}|{'-'*14}")
    print(f"{'Distancia (km)':<25} | {dist_a/1000:>12.3f} | {dist_b/1000:>12.3f}")
    print(f"{'Nodos en la Ruta':<25} | {len(camino_a):>12} | {len(camino_b):>12}")
    print(f"{'Nodos Explorados':<25} | {expl_a:>12} | {expl_b:>12}")
    print("=============================================")

    # 5. Crear el mapa interactivo con Folium
    mapa_interactivo = folium.Map(location=coords_origen, zoom_start=13)

    # Extraer coordenadas de cada ruta
    puntos_a = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino_a]
    puntos_b = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in camino_b]

    # ── Ruta A* clásico (azul) ────────────────────────────────────────────
    popup_a = f"""
    <b>A* Clásico</b><br>
    Distancia: {dist_a/1000:.3f} km<br>
    Nodos en ruta: {len(camino_a)}<br>
    Nodos explorados: {expl_a}
    """
    folium.PolyLine(
        locations=puntos_a,
        color="blue",
        weight=6,
        opacity=0.7,
        tooltip="A* Clásico",
        popup=folium.Popup(popup_a, max_width=250)
    ).add_to(mapa_interactivo)

    # ── Ruta A* Bidireccional (rojo) ──────────────────────────────────────
    popup_b = f"""
    <b>A* Bidireccional</b><br>
    Distancia: {dist_b/1000:.3f} km<br>
    Nodos en ruta: {len(camino_b)}<br>
    Nodos explorados: {expl_b}
    """
    folium.PolyLine(
        locations=puntos_b,
        color="red",
        weight=4,
        opacity=0.9,
        tooltip="A* Bidireccional",
        popup=folium.Popup(popup_b, max_width=250)
    ).add_to(mapa_interactivo)

    # ── Leyenda ───────────────────────────────────────────────────────────
    leyenda_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
                background-color: white; padding: 12px 16px; border-radius: 8px;
                border: 2px solid #ccc; font-family: Arial; font-size: 13px;">
        <b>Leyenda</b><br>
        <span style="color:blue;">&#9644;</span> A* Clásico<br>
        <span style="color:red;">&#9644;</span> A* Bidireccional
    </div>
    """
    mapa_interactivo.get_root().html.add_child(folium.Element(leyenda_html))

    # ── Marcadores de inicio y fin ────────────────────────────────────────
    folium.Marker(
        location=coords_origen,
        popup=f"<b>INICIO:</b> {lugar_origen}",
        icon=folium.Icon(color="green", icon="play")
    ).add_to(mapa_interactivo)

    folium.Marker(
        location=coords_destino,
        popup=f"<b>FIN:</b> {lugar_destino}",
        icon=folium.Icon(color="red", icon="stop")
    ).add_to(mapa_interactivo)

    # 6. Guardar el mapa
    nombre_html = "demo_ruta_lima.html"
    mapa_interactivo.save(nombre_html)

    print(f"\n¡Mapa interactivo guardado en '{nombre_html}'!")
    print("Abre o refresca el archivo en tu navegador para ver ambas rutas.")

except Exception as e:
    print(f"\nError al procesar la ruta: {e}")
    print("Asegúrate de escribir nombres de lugares reales o estar conectado a internet para la geocodificación.")