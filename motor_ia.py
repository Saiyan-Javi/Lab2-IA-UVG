import time
import math
import heapq

def cargar_laberinto(ruta_archivo):
    laberinto = []
    inicio = None
    salida = None
    
    with open(ruta_archivo, 'r') as f:
        for r, linea in enumerate(f):
            fila = list(linea.strip())
            if not fila: continue
            laberinto.append(fila)
            
            if '2' in fila:
                inicio = (r, fila.index('2'))
            if '3' in fila:
                salida = (r, fila.index('3'))
                
    return laberinto, inicio, salida

def heuristica_manhattan(actual, objetivo):
    return abs(actual[0] - objetivo[0]) + abs(actual[1] - objetivo[1])

def resolver_laberinto(laberinto, inicio, salida, algoritmo="A*"):
    inicio_tiempo = time.perf_counter()
    
    # Jerarquía estricta: Arriba, Derecha, Abajo, Izquierda
    movimientos = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    frontera = []
    heapq.heappush(frontera, (0, 0, inicio, [inicio])) 
    
    visitados = set()
    nodos_explorados = 0
    pasos_dfs = 0
    
    # Aquí guardamos el historial para la animación en Pygame
    historial_visitas = [] 
    
    while frontera:
        if algoritmo == "DFS":
            _, costo_g, actual, camino = heapq.heappop(frontera)
        else:
            prioridad, costo_g, actual, camino = heapq.heappop(frontera)
            
        if actual in visitados: 
            continue
            
        visitados.add(actual)
        historial_visitas.append(actual) # Fotograma para la animación
        nodos_explorados += 1
        
        # Si llegamos a la salida, retornamos los 4 datos que pide la interfaz
        if actual == salida:
            tiempo_total = time.perf_counter() - inicio_tiempo
            return camino, nodos_explorados, tiempo_total, historial_visitas
            
        r, c = actual
        
        for dr, dc in movimientos:
            nr, nc = r + dr, c + dc
            
            if 0 <= nr < len(laberinto) and 0 <= nc < len(laberinto[0]):
                if laberinto[nr][nc] in ['0', '2', '3'] and (nr, nc) not in visitados:
                    nuevo_camino = camino + [(nr, nc)]
                    nuevo_costo = costo_g + 1
                    
                    if algoritmo == "BFS": 
                        prioridad = nuevo_costo
                    elif algoritmo == "DFS": 
                        pasos_dfs -= 1
                        prioridad = pasos_dfs
                    elif algoritmo == "GREEDY": 
                        prioridad = heuristica_manhattan((nr, nc), salida)
                    elif algoritmo == "A*": 
                        prioridad = nuevo_costo + heuristica_manhattan((nr, nc), salida)
                        
                    heapq.heappush(frontera, (prioridad, nuevo_costo, (nr, nc), nuevo_camino))
                    
    tiempo_total = time.perf_counter() - inicio_tiempo
    return None, nodos_explorados, tiempo_total, historial_visitas