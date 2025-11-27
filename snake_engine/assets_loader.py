# assets_loader.py
import pygame
from .config import ANCHO, ALTO, LONGITUD_BLOQUE

def cargar_recursos() -> tuple:
    """
    Carga, optimiza y escala todos los recursos multimedia del juego (Imágenes, Sonidos, Fuentes).

    Esta función centraliza la gestión de assets para evitar cargar archivos múltiples veces
    durante el bucle del juego, lo cual optimiza el rendimiento y el uso de memoria RAM.

    Returns:
        tuple: Contiene 3 diccionarios:
            1. img (dict): Imágenes procesadas (Surface) accesibles por claves (ej: 'head', 'apple').
            2. snd (dict): Efectos de sonido (Sound) accesibles por claves (ej: 'eat_red').
            3. fonts (dict): Fuentes de texto (Font) accesibles por claves (ej: 'score').
    """
    
    # ==============================================================================
    # 1. CARGA DE IMÁGENES (SPRITES)
    # ==============================================================================
    img = {}
    
    # --- PARTES DE LA SERPIENTE ---
    # Nota sobre .convert_alpha(): Es crucial para el rendimiento. Convierte el formato de píxeles
    # de la imagen al mismo formato que la pantalla, preservando la transparencia. 
    # Sin esto, Pygame tendría que convertir la imagen en cada frame (60 veces por seg), causando lag.

    # Cabeza
    head = pygame.image.load("assets/images/head.png").convert_alpha()
    # Escalamos la imagen al tamaño exacto de la cuadrícula lógica (LONGITUD_BLOQUE)
    # para evitar discrepancias entre lo que se ve y la detección de colisiones.
    img['head'] = pygame.transform.scale(head, (LONGITUD_BLOQUE, LONGITUD_BLOQUE))

    # Cuerpo Recto
    body = pygame.image.load("assets/images/body.png").convert_alpha()
    img['body'] = pygame.transform.scale(body, (LONGITUD_BLOQUE, LONGITUD_BLOQUE))

    # Cola
    tail = pygame.image.load("assets/images/tail.png").convert_alpha()
    img['tail'] = pygame.transform.scale(tail, (LONGITUD_BLOQUE, LONGITUD_BLOQUE))

    # Curvas del cuerpo
    # Se cargan las 4 direcciones de las curvas en un bucle para evitar código repetitivo.
    # Las claves son: 'curve_ur', 'curve_ul', 'curve_dr', 'curve_dl'
    curves = ['curve_ur', 'curve_ul', 'curve_dr', 'curve_dl']
    for c in curves:
        image = pygame.image.load(f"assets/images/{c}.png").convert_alpha()
        img[c] = pygame.transform.scale(image, (LONGITUD_BLOQUE, LONGITUD_BLOQUE))

    # --- ELEMENTOS DEL JUEGO ---
    
    # Manzana Roja
    apple = pygame.image.load("assets/images/apple.png").convert_alpha() 
    # Escalamos a '40px x 40px' (el doble del bloque) para que la comida destaque visualmente
    # y sea más fácil de ver para el jugador, aunque la hitbox lógica sea el centro.
    img['apple'] = pygame.transform.scale(apple, (40, 40)) 

    # Manzana Platinum (Especial)
    platinum = pygame.image.load("assets/images/platinum.png").convert_alpha()
    img['platinum'] = pygame.transform.scale(platinum, (40, 40))

    # Fondo del Nivel
    fondo = pygame.image.load("assets/images/fondo.png").convert_alpha()
    # El fondo debe cubrir toda la ventana definida en config.py
    img['fondo'] = pygame.transform.scale(fondo, (ANCHO, ALTO))

    # ==============================================================================
    # 2. CARGA DE SONIDOS (SFX)
    # ==============================================================================
    # Usamos pygame.mixer.Sound para efectos cortos. La música de fondo se maneja
    # con pygame.mixer.music (streaming) en el archivo 'main.py' y 'game_logic.py'.
    snd = {}
    snd['eat_red'] = pygame.mixer.Sound("assets/sound/snake_eating_red.wav")
    snd['eat_platinum'] = pygame.mixer.Sound("assets/sound/snake_eating_platinum.wav")
    snd['move'] = pygame.mixer.Sound("assets/sound/snake_moving.wav")
    snd['collision'] = pygame.mixer.Sound("assets/sound/snake_collision.wav")
    snd['game_over'] = pygame.mixer.Sound("assets/sound/game_over.wav")
    snd['menu'] = pygame.mixer.Sound("assets/sound/menu.wav")
    
    # ==============================================================================
    # 3. CARGA DE FUENTES (FONTS)
    # ==============================================================================
    fonts = {}
    # Fuente grande para el HUD (Puntaje y Vidas)
    fonts['score'] = pygame.font.SysFont("Arial", 30)
    # Fuente mediana para textos del menú
    fonts['menu'] = pygame.font.SysFont("Arial", 20)

    # Devolvemos los tres diccionarios empaquetados en una tupla
    return img, snd, fonts