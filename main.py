# main.py
"""
Punto de entrada principal del juego Snake.

Este script se encarga de:
1. Inicializar la ventana y el motor de Pygame.
2. Cargar todos los recursos (imágenes, sonidos) en memoria una sola vez.
3. Gestionar el Menú Principal y la navegación entre pantallas (Juego, Scores, Salir).
4. Manejar el bucle global de la aplicación.
"""
import pygame
import sys

# Importamos los componentes desde NUESTRA biblioteca local (snake_engine).
from snake_engine import (
    ANCHO, ALTO, NEGRO, ROJO,  # Constantes visuales
    cargar_recursos,           # Función de carga de assets
    game_loop,                 # Lógica principal del juego
    ScoreManager               # Gestor de puntuaciones
)

# ==============================================================================
# 1. INICIALIZACIÓN DE PYGAME Y VENTANA
# ==============================================================================
pygame.init()       # Inicia módulos de video, eventos, etc.
pygame.mixer.init() # Inicia el sistema de sonido

# Configuración de la pantalla
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Snake Game Ver.2.1")
clock = pygame.time.Clock() # Reloj para controlar los FPS en los menús

# ==============================================================================
# 2. CARGA DE RECURSOS (ASSETS)
# ==============================================================================
try:
    # Cargamos imágenes, sonidos y fuentes una sola vez al iniciar la app.
    # Pasaremos estos diccionarios a las funciones del juego para no recargar archivos.
    imgs, snds, fonts = cargar_recursos()
    
    # La música de fondo se carga en el 'stream'
    pygame.mixer.music.load("assets/sound/background.mp3")

except Exception as e:
    # Si falta algún archivo, mostramos el error y cerramos para evitar crasheos.
    print(f"Error crítico cargando assets: {e}")
    sys.exit()

# Instanciamos el gestor de puntuaciones
score_manager = ScoreManager()

# ==============================================================================
# 3. LÓGICA DEL MENÚ
# ==============================================================================
def menu():
    """
    Despliega el menú principal y gestiona el flujo de la aplicación.
    
    Mantiene al usuario en un bucle hasta que decida salir. Desde aquí se 
    lanza el bucle del juego (game_loop) o se muestran los puntajes.
    """
    
    # Nos aseguramos de que la música del juego esté detenida al estar en el menú
    pygame.mixer.music.stop()
    
    salir = False
    
    while not salir:
        # Limpiamos pantalla
        pantalla.fill(NEGRO)

        # --- RENDERIZADO DE LA INTERFAZ (UI) ---
        # Usamos el diccionario 'fonts' que cargamos previamente
        titulo = fonts['score'].render("SNAKE", True, ROJO)
        # Centramos el título horizontalmente
        pantalla.blit(titulo, titulo.get_rect(center=(ANCHO // 2, 100)))

        # Opciones
        op1 = fonts['menu'].render("1 -> Jugar", True, ROJO)
        pantalla.blit(op1, op1.get_rect(center=(ANCHO // 2, 180)))

        op2 = fonts['menu'].render("2 -> Scores", True, ROJO)
        pantalla.blit(op2, op2.get_rect(center=(ANCHO // 2, 220)))

        op3 = fonts['menu'].render("3 -> Salir", True, ROJO)
        pantalla.blit(op3, op3.get_rect(center=(ANCHO // 2, 260)))

        # Actualizamos el display
        pygame.display.update()

        # --- MANEJO DE EVENTOS ---
        for event in pygame.event.get():
            # Cierre desde la 'X' de la ventana
            if event.type == pygame.QUIT:
                salir = True
            
            if event.type == pygame.KEYDOWN:
                
                # --- OPCIÓN 1: JUGAR ---
                if event.key == pygame.K_1:
                    snds['menu'].play()
                    
                    # Bucle de control de partida:
                    # Permite reiniciar el juego ('C') sin volver al menú principal.
                    jugando = True
                    
                    while jugando:
                        # Ejecutamos el juego y esperamos su valor de retorno.
                        # Pasamos todos los assets cargados para que el juego los use.
                        resultado = game_loop(pantalla, clock, imgs, snds, fonts, score_manager)
                        
                        # Analizamos qué pasó en el juego:
                        if resultado == "quit":
                            # El usuario cerró la ventana DENTRO del juego
                            jugando = False
                            salir = True # Cerramos también el menú
                            
                        elif resultado != "restart":
                            # El usuario perdió y eligió 'Q' (Salir al menú)
                            jugando = False
                        
                        # Si resultado == "restart", el while jugando se repite y empieza nueva partida.
                    
                    # Al volver al menú, detenemos la música de fondo del juego
                    pygame.mixer.music.stop()

                # --- OPCIÓN 2: VER SCORES ---
                elif event.key == pygame.K_2:
                    snds['menu'].play()
                    
                    # Limpiamos pantalla y dibujamos la tabla
                    pantalla.fill((0, 0, 30))
                    score_manager.draw_scores(pantalla, ANCHO)
                    pygame.display.update()
                    
                    # Pequeña pausa para leer
                    pygame.time.delay(5000)

                # --- OPCIÓN 3: SALIR ---
                elif event.key == pygame.K_3:
                    snds['menu'].play()
                    pygame.time.delay(1000) # Esperamos a que suene el efecto
                    salir = True

    # Cierre ordenado de recursos
    pygame.quit()
    sys.exit()

# Bloque de ejecución principal
menu()