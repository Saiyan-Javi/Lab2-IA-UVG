import pygame
import sys
import tkinter as tk
from tkinter import filedialog
from motor_ia import cargar_laberinto, resolver_laberinto

# --- CONFIGURACIÓN DE COLORES ---
BLANCO = (255, 255, 255); NEGRO = (0, 0, 0); GRIS = (220, 220, 220)
VERDE = (0, 200, 0); ROJO = (200, 0, 0); AZUL = (0, 0, 255)
AMARILLO = (255, 230, 100); GRIS_OSCURO = (100, 100, 100)

def seleccionar_archivo():
    """Abre el explorador de archivos de Windows para elegir el laberinto."""
    root = tk.Tk()
    root.withdraw() # Oculta la ventana de fondo de tkinter
    ruta = filedialog.askopenfilename(
        title="Selecciona el laberinto", 
        filetypes=[("Archivos de texto", "*.txt")]
    )
    root.destroy()
    return ruta

def dibujar_texto(pantalla, fuente, texto, x, y, color=NEGRO):
    superficie = fuente.render(texto, True, color)
    pantalla.blit(superficie, (x, y))

def main():
    pygame.init()
    # Ventana más ancha: 800px para el laberinto + 300px para el panel lateral
    pantalla = pygame.display.set_mode((1100, 800))
    pygame.display.set_caption("Maze Solver - Presentación en Vivo")
    fuente_normal = pygame.font.SysFont("Segoe UI", 22)
    fuente_bold = pygame.font.SysFont("Segoe UI", 24, bold=True)
    reloj = pygame.time.Clock()

    # Variables de estado del laberinto
    laberinto, inicio, salida = None, None, None
    camino, historial = [], []
    nodos_totales, tiempo_ejecucion = 0, 0.0
    algoritmo_actual = "A*"

    # Variables para el "reproductor" de video
    fotograma_actual = 0
    nodos_dibujados = set()
    animando = False
    mostrar_camino = False

    # Definición de las áreas de los botones en el panel lateral
    btn_cargar = pygame.Rect(820, 20, 260, 50)
    btn_bfs = pygame.Rect(820, 110, 120, 40)
    btn_dfs = pygame.Rect(960, 110, 120, 40)
    btn_greedy = pygame.Rect(820, 160, 120, 40)
    btn_astar = pygame.Rect(960, 160, 120, 40)

    corriendo = True
    while corriendo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
                
            # --- DETECCIÓN DE CLICS ---
            if evento.type == pygame.MOUSEBUTTONDOWN:
                pos = evento.pos
                
                # 1. Botón: Cargar Archivo
                if btn_cargar.collidepoint(pos):
                    ruta = seleccionar_archivo()
                    if ruta:
                        laberinto, inicio, salida = cargar_laberinto(ruta)
                        # Reiniciar datos
                        camino, historial = [], []
                        nodos_totales, tiempo_ejecucion = 0, 0.0
                        animando, mostrar_camino = False, False
                        nodos_dibujados.clear()

                # 2. Botones de Algoritmos (Solo funcionan si hay un laberinto cargado)
                elif laberinto: 
                    cambio_algoritmo = False
                    if btn_bfs.collidepoint(pos): algoritmo_actual = "BFS"; cambio_algoritmo = True
                    elif btn_dfs.collidepoint(pos): algoritmo_actual = "DFS"; cambio_algoritmo = True
                    elif btn_greedy.collidepoint(pos): algoritmo_actual = "GREEDY"; cambio_algoritmo = True
                    elif btn_astar.collidepoint(pos): algoritmo_actual = "A*"; cambio_algoritmo = True

                    # Si el usuario eligió un algoritmo, calculamos la ruta al instante y preparamos la animación
                    if cambio_algoritmo:
                        camino, nodos_totales, tiempo_ejecucion, historial = resolver_laberinto(laberinto, inicio, salida, algoritmo_actual)
                        fotograma_actual = 0
                        nodos_dibujados.clear()
                        animando = True
                        mostrar_camino = False

        pantalla.fill(BLANCO)

        # ==========================================
        # DIBUJAR PANEL LATERAL (Interfaz Gráfica)
        # ==========================================
        pygame.draw.rect(pantalla, GRIS, (800, 0, 300, 800))
        pygame.draw.line(pantalla, GRIS_OSCURO, (800, 0), (800, 800), 3)

        # Botón Cargar
        pygame.draw.rect(pantalla, NEGRO, btn_cargar, border_radius=5)
        dibujar_texto(pantalla, fuente_bold, "Cargar Laberinto", 860, 30, BLANCO)

        # Botones de Algoritmos
        dibujar_texto(pantalla, fuente_bold, "Seleccionar Algoritmo:", 820, 80)
        
        pygame.draw.rect(pantalla, NEGRO if algoritmo_actual=="BFS" else BLANCO, btn_bfs, border_radius=5)
        dibujar_texto(pantalla, fuente_normal, "BFS", 860, 115, BLANCO if algoritmo_actual=="BFS" else NEGRO)

        pygame.draw.rect(pantalla, NEGRO if algoritmo_actual=="DFS" else BLANCO, btn_dfs, border_radius=5)
        dibujar_texto(pantalla, fuente_normal, "DFS", 1000, 115, BLANCO if algoritmo_actual=="DFS" else NEGRO)

        pygame.draw.rect(pantalla, NEGRO if algoritmo_actual=="GREEDY" else BLANCO, btn_greedy, border_radius=5)
        dibujar_texto(pantalla, fuente_normal, "Greedy", 845, 165, BLANCO if algoritmo_actual=="GREEDY" else NEGRO)

        pygame.draw.rect(pantalla, NEGRO if algoritmo_actual=="A*" else BLANCO, btn_astar, border_radius=5)
        dibujar_texto(pantalla, fuente_normal, "A*", 1010, 165, BLANCO if algoritmo_actual=="A*" else NEGRO)

        # Resultados (Requisitos de la rúbrica)
        dibujar_texto(pantalla, fuente_bold, "MÉTRICAS DE DESEMPEÑO:", 820, 240)
        dibujar_texto(pantalla, fuente_normal, f"Algoritmo: {algoritmo_actual}", 820, 280)
        
        dibujar_texto(pantalla, fuente_normal, f"Nodos visitados:", 820, 330)
        dibujar_texto(pantalla, fuente_bold, f"{nodos_totales}", 820, 360, ROJO)
        
        largo = len(camino) if camino else 0
        dibujar_texto(pantalla, fuente_normal, f"Largo del camino:", 820, 410)
        dibujar_texto(pantalla, fuente_bold, f"{largo} pasos", 820, 440, AZUL)
        
        dibujar_texto(pantalla, fuente_normal, f"Tiempo de ejecución:", 820, 490)
        dibujar_texto(pantalla, fuente_bold, f"{tiempo_ejecucion:.5f} s", 820, 520, VERDE)

        # ==========================================
        # DIBUJAR LABERINTO Y ANIMACIÓN
        # ==========================================
        if laberinto:
            # Calcular tamaño de la celda para que quepa en el espacio de 800x800
            tamaño_celda = min(800 // len(laberinto[0]), 800 // len(laberinto))
            offset_x = (800 - (len(laberinto[0]) * tamaño_celda)) // 2 # Centrar horizontalmente

            # Lógica de reproducción
            if animando:
                if fotograma_actual < len(historial):
                    # Acelerar la animación dibujando varios nodos por frame
                    pasos_por_frame = max(1, len(historial) // 50) 
                    for _ in range(pasos_por_frame):
                        if fotograma_actual < len(historial):
                            nodos_dibujados.add(historial[fotograma_actual])
                            fotograma_actual += 1
                else:
                    animando = False
                    mostrar_camino = True

            # Dibujar matriz
            for f in range(len(laberinto)):
                for c in range(len(laberinto[0])):
                    x = offset_x + c * tamaño_celda
                    y = f * tamaño_celda
                    val = laberinto[f][c]
                    
                    color = BLANCO
                    if val == '1': color = NEGRO
                    elif val == '2': color = VERDE
                    elif val == '3': color = ROJO
                    elif mostrar_camino and camino and (f, c) in camino: color = AZUL
                    elif (f, c) in nodos_dibujados: color = AMARILLO

                    # Si es un camino libre o explorado, dibujar un pequeño borde para que parezca cuadrícula
                    pygame.draw.rect(pantalla, color, (x, y, tamaño_celda, tamaño_celda))
                    if color in [BLANCO, AMARILLO, AZUL]:
                        pygame.draw.rect(pantalla, GRIS, (x, y, tamaño_celda, tamaño_celda), 1)

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()