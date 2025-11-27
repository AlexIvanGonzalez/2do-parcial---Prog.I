# calculos.py
import random

def sumatoria_scores(lista_puntajes: list) -> int:
    """
    Calcula la sumatoria total de una lista de puntajes (scores).

    Esta función recorre todos los elementos de la lista 'lista_puntajes', 
    y suma todos los números para obtener el puntaje total.

    Args:
        lista_puntajes (list): Una lista de puntajes (enteros).

    Returns:
        int: El valor total de la suma de los puntajes. Retorna 0 si la lista está vacía.
    """
    # 1. Inicialización del acumulador
    acumulador_score = 0

    # 2. Validación de lista vacía
    # Si la lista no tiene elementos, retornamos 0 inmediatamente para evitar errores o procesos innecesarios.
    if not lista_puntajes:
        return 0
    
    # 3. Iteración sobre la lista
    for i in range(len(lista_puntajes)):
        acumulador_score += lista_puntajes[i]

    return acumulador_score

def posicion_random(ancho: int, largo: int, longitud_bloque: int) -> tuple:
    """
    Genera una posición aleatoria (x, y) para la comida, alineada perfectamente a la cuadrícula del juego.

    Esta función calcula coordenadas que son múltiplos exactos de 'longitud_bloque'.
    Esto asegura que el objeto no aparezca a mitad de camino entre dos "casillas" de la grilla.

    Funcionamiento de la fórmula:
        1. random.randrange(0, limite - bloque): Genera un número aleatorio R dentro de los límites de la pantalla.
        Restamos un bloque al límite para asegurar que la comida no se dibuje fuera del borde derecho/inferior.
        2. / longitud_bloque: Divide R por el tamaño del bloque para obtener la posición en "cantidad de bloques" (ej: 5.4 bloques).
        3. round(...): Redondea al entero más cercano para "ajustar" a la grilla y forzar la alineación (ej: 5.4 pasa a 5).
        4. * longitud_bloque: Multiplica de nuevo para obtener la coordenada exacta en píxeles reales(ej: 5 * 20 = 100px).

    Args:
        ancho (int): El ancho total de la pantalla o área de juego (Límite en el eje X).
        largo (int): El alto total de la pantalla o área de juego (Límite en el eje Y).
        longitud_bloque (int): El tamaño en píxeles de cada celda o bloque de la cuadrícula (ej. 20px).

    Returns:
        tuple: Una tupla (x, y) con dos números enteros que representan las coordenadas alineadas.
    """

    # Cálculo de la coordenada X
    # Se asegura de que sea un múltiplo de longitud_bloque dentro del ancho permitido.
    valor_x = round(random.randrange(0, ancho - longitud_bloque) / longitud_bloque) * longitud_bloque

    # Cálculo de la coordenada Y
    valor_y = round(random.randrange(0, largo - longitud_bloque) / longitud_bloque) * longitud_bloque
    
    # Retornamos ambos valores empaquetados en una tupla
    return valor_x , valor_y