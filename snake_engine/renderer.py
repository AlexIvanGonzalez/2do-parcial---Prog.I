# renderer.py
import pygame
import math
from .config import ANCHO, LONGITUD_BLOQUE, NEGRO, ROJO

def dibujar_snake(pantalla, posicion_snake: list, direccion_snake: list, imagenes: dict):
    """
    Renderiza gráficamente la serpiente completa en la pantalla, manejando 
    la orientación de la cabeza, la cola, los segmentos rectos y las curvas del cuerpo.

    La función recorre la lista de posiciones de la serpiente y determina qué sprite 
    (imagen) dibujar y con qué rotación, basándose en la relación vectorial entre 
    el segmento anterior, el actual y el siguiente.

    Lógica de renderizado:
    1. **Cuerpo (Bucle):** Itera sobre los segmentos intermedios (excluyendo cabeza y cola).
       - Calcula vectores de entrada (dir1) y salida (dir2).
       - Si dir1 != dir2, es una esquina: Selecciona la imagen de curva correcta (dr, dl, ul, ur).
       - Si dir1 == dir2, es recto: Rota la imagen del cuerpo según el ángulo de movimiento.
    2. **Cola:** Calcula la dirección desde el último segmento hacia el penúltimo para rotar la cola.
    3. **Cabeza:** Usa la dirección actual de movimiento (`direccion_snake`) para rotar la cabeza.

    Args:
        pantalla (Surface): La superficie de Pygame donde se dibujará la serpiente.
        posicion_snake (list): Lista de listas [x, y] que representan las coordenadas de cada segmento.
                               El último elemento es la cabeza [-1], el primero es la cola [0].
        direccion_snake (list): Lista [x, y] que indica el vector de movimiento actual de la cabeza 
                                 (ej: [1, 0] para derecha).
        imagenes (dict): Diccionario que contiene las imágenes cargadas (head, body, tail, curvas).

    Dependencias:
        - Requiere importar LONGITUD_BLOQUE de .config para calcular las direcciones de las curvas.
    """
    
    # ==============================================================================
    # 1. DIBUJO DEL CUERPO Y CURVAS
    # ==============================================================================
    # Iteramos desde el segundo segmento [1] hasta el anteúltimo [-2] (el cuerpo interior)
    for i in range(1, len(posicion_snake) - 1):
        previa = posicion_snake[i - 1]   # Segmento anterior (hacia la cola)
        actual = posicion_snake[i]       # Segmento actual que estamos dibujando
        siguiente = posicion_snake[i + 1] # Segmento siguiente (hacia la cabeza)

        # Calculamos los vectores de dirección entre segmentos para saber "de dónde vengo = dir1 y a dónde voy = dir2"
        dir1 = (actual[0] - previa[0], actual[1] - previa[1])       # Vector Entrada
        dir2 = (siguiente[0] - actual[0], siguiente[1] - actual[1]) # Vector Salida

        # --- A. ESQUINAS (Giro) ---
        # Si la dirección de entrada es distinta a la de salida, hay una curva.
        if dir1 != dir2:
            # Lógica para determinar qué imagen de curva usar.
            # dr: Down-Right | dl: Down-Left | ul: Up-Left | ur: Up-Right
            
            if dir1 == (0, -LONGITUD_BLOQUE) and dir2 == (LONGITUD_BLOQUE, 0) or \
               dir2 == (0, LONGITUD_BLOQUE) and dir1 == (-LONGITUD_BLOQUE, 0):
                img = imagenes['curve_dr']
                
            elif dir1 == (0, -LONGITUD_BLOQUE) and dir2 == (-LONGITUD_BLOQUE, 0) or \
                 dir2 == (0, LONGITUD_BLOQUE) and dir1 == (LONGITUD_BLOQUE, 0):
                img = imagenes['curve_dl']
                
            elif dir1 == (0, LONGITUD_BLOQUE) and dir2 == (-LONGITUD_BLOQUE, 0) or \
                 dir2 == (0, -LONGITUD_BLOQUE) and dir1 == (LONGITUD_BLOQUE, 0):
                img = imagenes['curve_ul']
                
            elif dir1 == (0, LONGITUD_BLOQUE) and dir2 == (LONGITUD_BLOQUE, 0) or \
                 dir2 == (0, -LONGITUD_BLOQUE) and dir1 == (-LONGITUD_BLOQUE, 0):
                img = imagenes['curve_ur']
            else:
                img = imagenes['body'] # Fallback por seguridad si falla la lógica
        
        # --- B. RECTO ---
        else:
            # Si las direcciones son iguales, es un segmento recto.
            # Calculamos el ángulo usando arcotangente (atan2) para rotar la imagen.
            # Se suma 90 grados porque los sprites suelen apuntar hacia arriba por defecto.
            angulo = math.degrees(math.atan2(-dir2[1], dir2[0])) + 90
            img = pygame.transform.rotate(imagenes['body'], angulo)

        # Dibujamos el segmento centrado en su posición lógica
        rect = img.get_rect(center=actual)
        pantalla.blit(img, rect)
    
    # ==============================================================================
    # 2. DIBUJO DE LA COLA
    # ==============================================================================
    if len(posicion_snake) >= 2:
        # Calculamos la dirección de la cola basándonos en el segmento inmediatamente siguiente (posicion_snake[1])
        cola_dir = (posicion_snake[0][0] - posicion_snake[1][0], posicion_snake[0][1] - posicion_snake[1][1])
        
        # Calculamos rotación
        cola__angulo = math.degrees(math.atan2(-cola_dir[1], cola_dir[0])) + 90
        cola_rotada = pygame.transform.rotate(imagenes['tail'], cola__angulo)
        
        # Dibujamos
        pantalla.blit(cola_rotada, cola_rotada.get_rect(center=posicion_snake[0]))
    
    # ==============================================================================
    # 3. DIBUJO DE LA CABEZA
    # ==============================================================================
    cabeza = posicion_snake[-1]
    
    # La cabeza se rota según la dirección actual del input del jugador (o movimiento actual)
    angulo = math.degrees(math.atan2(-direccion_snake[1], direccion_snake[0])) + 90
    cabeza_rotada = pygame.transform.rotate(imagenes['head'], angulo)
    
    pantalla.blit(cabeza_rotada, cabeza_rotada.get_rect(center=cabeza))

def mostrar_score_vidas(pantalla, fuente, score: int, vidas: int, tipo_de_score="Score"):
    """
    Renderiza y muestra la información esencial del juego (HUD) centrada en la parte superior.

    Esta función se encarga de dibujar el texto del puntaje actual y el contador de vidas.
    Utiliza el método 'get_rect(midtop=...)' para alinear dinámicamente los textos al
    centro horizontal de la pantalla, asegurando que se vean bien sin importar la longitud
    del número (ej: "Score: 10" vs "Score: 10000").

    Args:
        pantalla (Surface): La superficie principal de Pygame donde se dibujará el HUD.
        fuente (Font): El objeto de fuente de Pygame usado para renderizar el texto.
        score (int): El valor numérico del puntaje a mostrar.
        vidas (int): La cantidad de vidas restantes. Si es negativo, no se dibuja este campo.
        tipo_de_score (str, optional): Texto descriptivo antes del puntaje. Por defecto es "Score".

    Dependencias:
        - Requiere las constantes globales ANCHO, NEGRO y ROJO definidas en config.py.
    """
    
    # --- 1. DIBUJAR SCORE ---
    # Renderizamos el texto en memoria. True activa el 'antialias' para bordes suaves.
    texto_score = fuente.render(f"{tipo_de_score}: {score}", True, NEGRO)
    
    # Obtenemos el rectángulo del texto y alineamos su punto 'midtop' (centro superior)
    # con el centro horizontal de la pantalla (ANCHO // 2) y bajamos 10px (y = 10px).
    rect_score = texto_score.get_rect(midtop=(ANCHO // 2, 10))
    
    # Dibujamos el texto en la pantalla en la posición calculada
    pantalla.blit(texto_score, rect_score)
    
    # --- 2. DIBUJAR VIDAS ---
    # Solo mostramos las vidas si el jugador tiene 0 o más (evita mostrar vidas negativas al morir)
    if vidas >= 0: 
        texto_vidas = fuente.render(f"Vidas: {vidas}", True, ROJO)
        
        # Posicionamos las vidas alineadas también al centro (ANCHO // 2).
        # Usamos 'y = 55' para dejar un margen vertical respecto al score (que está en y = 10px).
        rect_vidas = texto_vidas.get_rect(midtop=(ANCHO // 2, 55))
        
        pantalla.blit(texto_vidas, rect_vidas)