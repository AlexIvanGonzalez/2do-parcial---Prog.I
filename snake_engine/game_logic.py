# game.py
"""
Módulo de Lógica del Juego.

Este archivo contiene la función principal `game_loop`, que encapsula toda la 
mecánica de una partida: movimiento, colisiones, puntuación, estados de Game Over 
y manejo de eventos dentro de la sesión de juego.
"""
import pygame
import random
from .config import *
from .calculos import posicion_random, sumatoria_scores 
from .renderer import dibujar_snake, mostrar_score_vidas

def game_loop(pantalla, clock, imgs, snds, fonts, score_manager):
    """
    Ejecuta el bucle principal de una partida de Snake.

    Args:
        pantalla (Surface): Superficie principal donde dibujar.
        clock (Clock): Reloj para controlar los FPS.
        imgs (dict): Diccionario con las imágenes cargadas.
        snds (dict): Diccionario con los sonidos cargados.
        fonts (dict): Diccionario con las fuentes cargadas.
        score_manager (ScoreManager): Instancia para gestionar los records.

    Returns:
        str | None: 
            - "quit": Si el usuario cierra la ventana o presiona salir.
            - "restart": Si el usuario elige reiniciar tras un Game Over.
            - None: Si vuelve al menú principal voluntariamente.
    """
    # ==============================================================================
    # 1. INICIALIZACIÓN DE VARIABLES DE LA PARTIDA
    # ==============================================================================
    vidas = 3                # Vidas iniciales del jugador
    score = 0                # Puntaje actual (Al morir se reinicia y se guarda en 'score_lista')
    score_lista = []         # Historial de puntajes por vida para sumar al final 'score_final'
    game_over = False        # Controla el bucle principal
    game_close = False       # Controla el estado de "Choque/Muerte"
    direccion_snake = [1, 0] # Vector de dirección inicial [x, y] (Derecha -> [1, 0])

    # Variables auxiliares para High Score
    scores_globales = False
    
    # Configuración de Audio
    esta_muteado = False
    volumen = 0.5
    pygame.mixer.music.play(-1) # -1 = Loop infinito
    pygame.mixer.music.set_volume(volumen)

    # Configuración de Velocidad
    vel_snake = 6
    velocidad_incremento = 1.2

    #--- Posición Inicial de la Serpiente (Spawn) ---
    # Calculamos el centro y lo ajustamos a la cuadrícula (Grid Snapping)
    x, y = ANCHO // 2, ALTO // 2 # Obtengo cordenada inicial en x e y (centro de pantalla). "Spawn"

    # La serpiente se mueve en bloques de 'longitud_bloque', por lo que 'x e y' deben estar alineados a la cuadrícula
    x = round(x / LONGITUD_BLOQUE) * LONGITUD_BLOQUE + LONGITUD_BLOQUE / 2
    y = round(y / LONGITUD_BLOQUE) * LONGITUD_BLOQUE + LONGITUD_BLOQUE / 2
    
    dx, dy = 0, 0           # Delta de movimiento (cambio por frame): Distancia de la cabeza de la serpiente en x e y
    lista_snake = []        # Lista de segmentos de la serpiente [[x,y], [x,y]...] -> [[Cola], ..., [Cabeza]]
    longitud_snake = 1      # Largo o longitud total de la serpiente
    sonido_no_reproducido = False

    # --- Comida Inicial ---
    comida_x, comida_y = posicion_random(ANCHO, ALTO, LONGITUD_BLOQUE)
    # Ajustamos al centro del bloque visualmente
    comida_x += LONGITUD_BLOQUE / 2
    comida_y += LONGITUD_BLOQUE / 2
    # Probabilidad inicial de la manzana: 1 de 4 de ser especial
    es_especial = random.choice([False]*3 + [True])

    # ==============================================================================
    # 2. BUCLE PRINCIPAL DEL JUEGO
    # ==============================================================================
    while not game_over:
        # Dibujar fondo del nivel
        pantalla.blit(imgs['fondo'], (0, 0))

        if game_close:
            
            # CASO 1: GAME OVER TOTAL (0 Vidas)
            if vidas == 0:
                while game_close:
                    pygame.mixer.music.stop()
                    # Guardamos el último puntaje parcial si no se hizo antes
                    # Sonido y cálculo final (una sola vez)
                    if not sonido_no_reproducido:
                        score_lista.append(score)
                        snds['game_over'].play()
                        sonido_no_reproducido = True
                        score_final = sumatoria_scores(score_lista)
                        
                        # --- Lógica de High Score (Records) ---
                        while not scores_globales:
                            # 1. Primero mostramos la tabla actual (antes de modificarla)
                            pantalla.fill((0, 0, 30))
                            score_manager.draw_scores(pantalla, ANCHO)
                            pygame.display.update()
                            pygame.time.delay(3000)

                            # 2. Verificamos si hay record
                            if score_manager.is_high_score(score_final):
                                print("¡NUEVO RECORD!")
                                # ADVERTENCIA: input() congela la ventana de Pygame.
                                # El usuario debe mirar la consola/terminal.
                                nombre = input("Ingresa tu nombre en la consola -> ")
                                score_manager.add_score(nombre, score_final)
                                
                                # Refresco visual tras guardar
                                pantalla.fill((0, 0, 30))
                                score_manager.draw_scores(pantalla, ANCHO)
                                pygame.display.update()
                                pygame.time.delay(8000)
                            else:
                                print("Tu puntaje no está en el top 5")
                                pygame.time.delay(3000)
                            
                            scores_globales = True

                    # Pantalla de Opciones Finales
                    pantalla.fill(AZUL)
                    msg = fonts['score'].render("¡Game Over!", True, NEGRO)
                    msg2 = fonts['score'].render("'Q': Salir al menú | 'C': Reintentar", True, NEGRO)
                    
                    pantalla.blit(msg, msg.get_rect(center=(ANCHO // 2, ALTO // 2 - 20)))
                    pantalla.blit(msg2, msg2.get_rect(center=(ANCHO // 2, ALTO // 2 + 50)))
                    
                    # Mostrar puntaje acumulado final
                    mostrar_score_vidas(pantalla, fonts['score'], score_final, vidas, "Score Final")
                    pygame.display.update()

                    # Eventos del Game Over
                    for event in pygame.event.get():
                        if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_q:
                                snds['menu'].play()
                                pygame.time.delay(1000)
                                return # Vuelve al menú principal
                            if event.key == pygame.K_c:
                                snds['menu'].play()
                                pygame.time.delay(1000)
                                return "restart" # Indica al main.py que reinicie el bucle
                        if event.type == pygame.QUIT:
                            return "quit" # Cierra la aplicación

            # CASO 2: PERDER UNA VIDA (Respawn)
            elif vidas > 0:
                snds['collision'].play()
                vidas -= 1
                score_lista.append(score) # Guardamos puntaje de esta vida

                # Reseteamos variables de ronda
                score = 0
                vel_snake = 6
                game_close = False
                direccion_snake = [1, 0]
                
                # Reseteamos la posición de la serpiente (Centro)
                x, y = ANCHO // 2, ALTO // 2
                x = round(x / LONGITUD_BLOQUE) * LONGITUD_BLOQUE + LONGITUD_BLOQUE / 2
                y = round(y / LONGITUD_BLOQUE) * LONGITUD_BLOQUE + LONGITUD_BLOQUE / 2
                dx, dy = 0, 0
                lista_snake = []
                longitud_snake = 1

                continue # Saltamos al inicio del bucle while not game_over para re-dibujar

        # ----------------------------------------------------------------------
        # B. CONTROLES Y EVENTOS
        # ----------------------------------------------------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit" # Cierro el juego por completo
                #game_over = True # Cierro el juego y vuelvo al menú

            if event.type == pygame.KEYDOWN:
                # Mute
                if event.key == pygame.K_m: # Tecla 'M' para mutear/desmutear
                    if not esta_muteado:
                        pygame.mixer.music.set_volume(0.0) # Silenciar
                        esta_muteado = True
                    else:
                        pygame.mixer.music.set_volume(volumen) # Restaurar
                        esta_muteado = False
                
                # Retornar al menú en mitad de partida
                if event.key == pygame.K_r: # Tecla 'R' para retornar al menu
                    return 

                # Movimiento
                # Verificamos '!= [opuesto]' para evitar giros de 180 grados (muerte instantánea)
                if event.key == pygame.K_LEFT and direccion_snake != [1, 0]:
                    direccion_snake = [-1, 0] # Dirección donde se mueve la serpiente [x=-1, y=0] = 'x.Izq'
                    dx, dy = -LONGITUD_BLOQUE, 0 # Cantidad de bloques que avanza la serpiente (-20px hacia la Izq. en x)
                    snds['move'].play()
                elif event.key == pygame.K_RIGHT and direccion_snake != [-1, 0]:
                    direccion_snake = [1, 0]
                    dx, dy = LONGITUD_BLOQUE, 0
                    snds['move'].play()
                elif event.key == pygame.K_UP and direccion_snake != [0, 1]:
                    direccion_snake = [0, -1]
                    dx, dy = 0, -LONGITUD_BLOQUE
                    snds['move'].play()
                elif event.key == pygame.K_DOWN and direccion_snake != [0, -1]:
                    direccion_snake = [0, 1]
                    dx, dy = 0, LONGITUD_BLOQUE
                    snds['move'].play()
        
        # ----------------------------------------------------------------------
        # C. ACTUALIZACIÓN DE FÍSICAS
        # ----------------------------------------------------------------------
        # Actualizar la posición de la cabeza.
        # (dx y dy inician en 0, por lo que la serpiente espera hasta pulsar una tecla)
        x += dx # Posición de la cabeza de la serpiente
        y += dy

        # 1. Colisión con Bordes
        if x >= ANCHO or x < 0 or y >= ALTO or y < 0:
            game_close = True

        # 2. Renderizado de Comida
        img_comida = imgs['platinum'] if es_especial else imgs['apple']
        pantalla.blit(img_comida, img_comida.get_rect(center=(comida_x, comida_y)).topleft)

        # 3. Lógica del Cuerpo de la Serpiente
        head = [x, y]
        lista_snake.append(head) # Agregamos nueva cabeza

        # Mantenemos el tamaño correcto eliminando la cola vieja
        if len(lista_snake) > longitud_snake:
            del lista_snake[0]

        # 4. Colisión con el propio cuerpo
        # Revisamos todos los segmentos menos la cabeza actual
        for segmento in lista_snake[:-1]:
            if segmento == head:
                game_close = True

        # 5. Renderizado final
        dibujar_snake(pantalla, lista_snake, direccion_snake, imgs)
        mostrar_score_vidas(pantalla, fonts['score'], score, vidas)
        pygame.display.update()

        # ----------------------------------------------------------------------
        # D. LÓGICA DE COMER
        # ----------------------------------------------------------------------
        # Comprobamos la colisión cuando la cabeza de la serpiente (x, y) 
        # está en la misma posición de la comida (comida_x, comida_y)
        if x == comida_x and y == comida_y:
            viejo_score = score # Guardamos el score ANTES de sumar los puntos
            if es_especial: # Manzana Platinum
                snds['eat_platinum'].play()
                # Aumentar la puntuación y longitud
                score += 5
                longitud_snake += 5
            else: # Manzana normal
                snds['eat_red'].play()
                score += 1
                longitud_snake += 1
            
            # Aumento de dificultad cada 5 puntos
            # Calculamos en qué "nivel" de 5 estábamos y en cuál estamos ahora.
            # Ejemplo: 1 // 5 = 0.   6 // 5 = 1.  Como 0 < 1, significa que cruzamos un múltiplo de 5.
            if (viejo_score // 5) < (score // 5):
                vel_snake *= velocidad_incremento

            # Reubicar comida
            comida_x, comida_y = posicion_random(ANCHO, ALTO, LONGITUD_BLOQUE)
            comida_x += LONGITUD_BLOQUE / 2
            comida_y += LONGITUD_BLOQUE / 2
            # 1 de cada 6 veces será especial
            es_especial = random.choice([False]*5 + [True])

        # Control de FPS/Control de velocidad de la serpiente: usa el valor actual de snake_speed
        clock.tick(int(vel_snake))