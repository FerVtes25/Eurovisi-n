"""
Modulo para hacer cuestiones de trivia relacionadas con videos de Youtube. Creamos una clase TriviaVideo que extiende
a Trivia y almacena el id de reproduccion de video
"""

from abc import ABC, abstractmethod
from typing import List
from pathlib import Path

from .operaciones_coleccion import OperacionesEurovision
from .preguntas import Trivia


def extraer_id_url(url) -> str:
    """
    Para renderizar el juego, necesitamos extraer el id desde la url del video.
    Utilizamos expresiones regulares
    """
    try:
        return Path(url).name
    except:
        # Return id for Rick Roll
        return "dQw4w9WgXcQ"


class TriviaVideo(Trivia, ABC):
    """
    Clase abstracta que contiene los metodos que deben incorporar las preguntas asociadas a videos.
    """
    @property
    @abstractmethod
    def url(self) -> str:
        pass

    def to_dict(self):
        # Modifica el diccionario de Trivia con la url del video
        # y el tipo "video"
        super_dict = super().to_dict()
        super_dict["url"] = self.url
        # Extraemos el id de la URL
        super_dict["url_id"] = extraer_id_url(self.url)
        super_dict["tipo"] = "video"
        return super_dict


class PaisActuacion(TriviaVideo):
    """
    ¿Que pais represento la cancion?
    """
    def __init__(self, parametros: OperacionesEurovision):
        intentos = 5
        while intentos > 0:
            participacion = parametros.participacion_aleatoria(1)[0]
            if "video_url" in participacion:
                break
            intentos -= 1
        else:
            participacion = {"video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "pais": "Desconocido"}

        self._url = participacion["video_url"]
        self._respuesta = participacion.get("pais", "Desconocido")
        self._opciones_invalidas = parametros.paises_participantes_aleatorios(
            3, [{"$match": {"concursantes.pais": {"$ne": self._respuesta}}}]
        ) or []

    @property
    def url(self) -> str:
        return self._url

    @property
    def pregunta(self) -> str:
        return "¿A qué país representó esta canción?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> float:
        return 3


class NombreCancion(TriviaVideo):
    """
    ¿Cuál es el título de esta canción?

    NOTA: las opciones incorrectas se seleccionan entre canciones aleatorias
    diferentes a la correcta.
    """
    def __init__(self, parametros: OperacionesEurovision):
        intentos = 5
        while intentos > 0:
            participacion = parametros.participacion_aleatoria(1)[0]
            if "video_url" in participacion:
                break
            intentos -= 1
        else:
            participacion = {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "cancion": "Desconocida"
            }

        self._url = participacion["video_url"]
        self._respuesta = participacion.get("cancion", "Desconocida")

        # Opciones incorrectas: canciones distintas a la correcta
        pipeline = [
            {"$unwind": "$concursantes"},
            {"$match": {"concursantes.cancion": {"$ne": self._respuesta}}},
            {"$group": {"_id": "$concursantes.cancion"}},
            {"$sample": {"size": 3}}
        ]
        resultado = list(parametros.agregacion(pipeline))
        self._opciones_invalidas = [item["_id"] for item in resultado]

    @property
    def url(self) -> str:
        return self._url

    @property
    def pregunta(self) -> str:
        return "¿Cuál es el título de esta canción?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> float:
        return 2


class InterpreteCancion(TriviaVideo):
    """
    ¿Quién interpretó esta canción?

    NOTA: las opciones incorrectas se seleccionan de intérpretes aleatorios,
    excluyendo al intérprete correcto.
    """
    def __init__(self, parametros: OperacionesEurovision):
        intentos = 5
        while intentos > 0:
            participacion = parametros.participacion_aleatoria(1)[0]
            if "video_url" in participacion:
                break
            intentos -= 1
        else:
            participacion = {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "interprete": "Desconocido"
            }

        self._url = participacion["video_url"]
        self._respuesta = participacion.get("interprete", "Desconocido")

        # Opciones incorrectas: intérpretes aleatorios diferentes a la respuesta
        pipeline = [
            {"$unwind": "$concursantes"},
            {"$match": {"concursantes.interprete": {"$ne": self._respuesta}}},
            {"$group": {"_id": "$concursantes.interprete"}},
            {"$sample": {"size": 3}}
        ]
        resultado = list(parametros.agregacion(pipeline))
        self._opciones_invalidas = [item["_id"] for item in resultado]

    @property
    def url(self) -> str:
        return self._url

    @property
    def pregunta(self) -> str:
        return "¿Qué artista interpretó esta canción?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> float:
        return 4
