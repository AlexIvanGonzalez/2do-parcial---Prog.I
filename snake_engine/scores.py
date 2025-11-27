# Manejo del archivo score.json
import json
import os
import pygame

class ScoreManager:
    """
    Clase encargada de gestionar la persistencia y visualización de los puntajes altos.
    
    Funcionalidades principales:
    1. Cargar y guardar puntajes en un archivo JSON.
    2. Mantener una lista ordenada de los mejores puntajes (Top 5).
    3. Renderizar la tabla de puntajes en la pantalla usando Pygame.
    """
    def __init__(self, file_path="data/scores.json", max_scores=5):
        """
        Inicializa el gestor de puntajes.

        Args:
            file_path (str): Ruta relativa donde se guardará el archivo JSON.
            max_scores (int): Cantidad máxima de registros a guardar (Top X).
        """
        self.file_path = file_path
        self.max_scores = max_scores
        # Al instanciar la clase, intentamos cargar los puntajes existentes.
        self.scores = self.load_scores()
        
    def load_scores(self) -> list:
        """
        Carga los puntajes desde el archivo JSON si existe.

        Returns:
            list: Una lista de diccionarios [{'nombre': '...', 'puntaje': 100}, ...].
                  Retorna una lista vacía [] si el archivo no existe o está corrupto.
        """
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as file:
                try:
                    # json.load convierte el texto del archivo en objetos de Python (listas/dicts)
                    return json.load(file)
                except json.JSONDecodeError:
                    # Si el archivo está vacío o mal escrito, retornamos lista vacía para evitar crasheos.
                    return []
        else:
            return []
        
    def save_scores(self):
        """
        Guarda la lista actual de puntajes en el disco duro (Archivó scores.json).
        
        Crea la carpeta 'data' si no existe, asegurando que no haya errores
        de "Directorio no encontrado".
        """
        # os.path.dirname("data/scores.json") devuelve "data"
        # makedirs crea esa carpeta si no existe.
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        with open(self.file_path, "w") as file:
            # indent=4 hace que el JSON sea legible para humanos (con sangría)
            json.dump(self.scores, file, indent=4)
            
    def add_score(self, nombre: str, puntaje: int):
        """
        Agrega un nuevo puntaje, ordena la lista y conserva solo los mejores.

        Args:
            nombre (str): Nombre del jugador.
            puntaje (int): Puntos obtenidos.
        """
        # 1. Agregamos el nuevo registro al final de la lista
        self.scores.append({"nombre": nombre, "puntaje": puntaje})

        # 2. ORDENAMIENTO (Explicación de Lambda):
        # .sort() ordena la lista 'in-place' (modifica la original).
        # key=lambda x: x["puntaje"] le dice a Python: "Para ordenar, no mires el diccionario entero,
        # mira solo el valor de la clave 'puntaje' de cada elemento 'x'".
        # reverse=True ordena de MAYOR a MENOR (Descendente).
        self.scores.sort(key=lambda x: x["puntaje"], reverse=True) # ORDENA

        # 3. CORTE (Slicing):
        # Mantenemos solo desde el índice 0 hasta max_scores (ej: los primeros 5).
        # El resto se descarta.
        self.scores = self.scores[:self.max_scores] #DEJA LOS 5 MEJORES

        # 4. Guardamos los cambios en el archivo inmediatamente.
        self.save_scores()
        
    def is_high_score(self, score: int) -> bool:
        """
        Verifica si un puntaje merece entrar en la tabla de records.

        Args:
            score (int): El puntaje a evaluar.

        Returns:
            bool: True si entra en el Top 5, False si no.
        """
        # Caso A: La tabla aún no está llena (ej: hay 3 records y el máximo es 5).
        # Cualquier puntaje entra, incluso un 0.
        if len(self.scores) < self.max_scores:
            return True
        
        # Caso B: La tabla está llena.
        # Comparamos contra el ÚLTIMO de la lista (el más bajo del Top 5).
        # Si superamos al último, entramos (y él sale).
        return score > self.scores[-1]["puntaje"] # al menos tiene q ser mayor al ultimo

    def show_scores(self):
        """Imprime los puntajes en consola (Útil para depuración/debugging)."""
        print("\n Tabla de records")
        for i, s in enumerate(self.scores, start=1):
            print(f"{i}. {s["nombre"]} - {s["puntaje"]}")
            
    def draw_scores(self, pantalla, ancho: int):
        """
        Renderiza la tabla de puntajes gráficamente en la pantalla de Pygame.
        
        Args:
            pantalla (Surface): Superficie donde dibujar.
            ancho (int): Ancho de la pantalla para calcular el centro.
        """
        font_title = pygame.font.Font(None, 60)
        font_entry = pygame.font.Font(None, 36)
        
        # --- 1. Centrar el Título ---
        title = font_title.render("TOP 5 PUNTAJES", True, (255, 255, 0))
        # Obtenemos el rectángulo del texto y definimos su centro
        # center=(X, Y) -> X es la mitad del ancho, Y es la altura fija (100px)
        # get_rect(center=(x, y)) coloca el centro exacto de la imagen en esas coordenadas.
        title_rect = title.get_rect(center=(ancho // 2, 100))
        pantalla.blit(title, title_rect)
        
        y_offset = 180 # Altura inicial para el primer record
        
        # --- 2. Centrar cada entrada de la lista ---
        for i, s in enumerate(self.scores, start=1):
            ## Usamos comillas simples internas 'nombre' para no romper el f-string
            texto_score = f"{i}. {s['nombre']} - {s['puntaje']}"
            entry = font_entry.render(texto_score, True, (255, 255, 255)) # Blanco
            
            # centerx: Alinea horizontalmente al centro.
            # top: Alinea la parte superior del texto a y_offset.
            entry_rect = entry.get_rect(centerx=ancho // 2, top=y_offset)
            
            pantalla.blit(entry, entry_rect)
            y_offset += 40 # Bajamos 40 px para el siguiente nombre