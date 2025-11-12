"""
Modulo que contiene diferentes modelos de consulta para la seccion de "trivia".
"""
import random
from typing import List
from abc import ABC, abstractmethod
from .operaciones_coleccion import OperacionesEurovision


# Clases para encapsular las preguntas y respuestas generadas aleatoriamente
class Trivia(ABC):
    """
    Clase abstracta con los metodos que deben implementar todas las preguntas de trivia.
    """
    @abstractmethod
    def __init__(self, parametros: OperacionesEurovision):
        # Obligamos a que todos los constructores les pasen un objeto con los parametros aleatorios
        pass

    @property
    @abstractmethod
    def pregunta(self) -> str:
        """
        Pregunta que se debe mostrar
        """
        pass

    @property
    @abstractmethod
    def opciones_invalidas(self) -> List[str]:
        """
        Lista de opciones invalidas. Deben ser exactamente 3
        """
        pass

    @property
    @abstractmethod
    def respuesta(self) -> str:
        """
        Respuesta correcta
        """
        pass

    @property
    @abstractmethod
    def puntuacion(self) -> int:
        """
        Puntuacion asociada a la pregunta
        """
        pass

    def to_dict(self):
        # Asegurarse de que opciones_invalidas sea un iterable
        opciones_invalidas = self.opciones_invalidas or []

        # Sorteamos aleatoriamente las respuestas
        respuestas = [self.respuesta, *opciones_invalidas]
        random.shuffle(respuestas)

        # Funcion que genera la informacion que pasamos al script de trivia en el formato adecuado
        return {
            "pregunta": self.pregunta,
            "correcta": respuestas.index(self.respuesta),
            "respuestas": respuestas,
            "puntuacion": self.puntuacion,
            "tipo": "pregunta"
        }


class PrimerAnyoParticipacion(Trivia):
    """
    Pregunta que año fue el primero en el que participó un país seleccionado aleatoriamente.
    """
    def __init__(self, parametros: OperacionesEurovision):
        # Obtenemos un país aleatorio de la base de datos
        pipeline = [
            {"$sample": {"size": 1}},  # Seleccionamos un país aleatorio
            {"$unwind": "$concursantes"},  # Desplegamos los concursantes
            {"$group": {
                "_id": "$concursantes.pais",
                "primer_anyo": {"$min": "$anyo"}  # Obtenemos el primer año de participación
            }}
        ]
        resultado = list(parametros.agregacion(pipeline))

        if not resultado:
            raise ValueError("No se encontró información de participación para los países seleccionados.")
        
        pais_participacion = resultado[0]
        self.pais = pais_participacion["_id"]

        # Verificamos si el país tiene un primer año de participación
        self._respuesta = str(pais_participacion.get("primer_anyo", "No ha participado"))

        # Generamos opciones inválidas (años aleatorios que no sean el correcto)
        if self._respuesta != "No ha participado":
            # Obtener un rango de años disponibles
            anyos_disponibles = parametros.anyo_aleatorio(5)  # Obtener 5 años aleatorios

            # Eliminar el año correcto de las opciones inválidas
            opciones_invalidas = list(set(anyos_disponibles) - {int(self._respuesta)})
        else:
            opciones_invalidas = ["No ha participado", "No ha participado", "No ha participado"]

        self._opciones_invalidas = opciones_invalidas

    @property
    def pregunta(self) -> str:
        return f"¿En qué año participó por primera vez {self.pais}?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> int:
        """
        Puntuación asociada a la pregunta.
        """
        return 2


class CancionPais(Trivia):
    """
    Pregunta de qué país es el intérprete de una canción, dada el título de la canción.
    """

    def __init__(self, parametros: OperacionesEurovision):
        # Obtenemos una participación aleatoria
        participacion = parametros.participacion_aleatoria(1)[0]  # Obtenemos una única participación
        self._respuesta = participacion["pais"]
        self._cancion = participacion["cancion"]

        # Generamos opciones inválidas (países aleatorios que no sean el correcto)
        pipeline = [
            {"$unwind": "$concursantes"},
            {"$match": {"concursantes.pais": {"$ne": self._respuesta}}},  # Excluir el país correcto
            {"$group": {
                "_id": "$concursantes.pais",
                "canciones": {"$push": "$concursantes.cancion"}
            }},
            {"$sample": {"size": 3}}  # Obtener 3 canciones aleatorias de otros países
        ]

        # Realizamos la agregación en la base de datos
        resultado = list(parametros.agregacion(pipeline))
        if resultado:
            self._opciones_invalidas = [cancion for pais_data in resultado for cancion in pais_data["canciones"]]
        else:
            self._opciones_invalidas = []

    @property
    def pregunta(self) -> str:
        return f"¿De qué país es el intérprete de la canción '{self._cancion}'?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> int:
        """
        Puntuación asociada a la pregunta.
        """
        return 1



class MejorClasificacion(Trivia):
    """
    Pregunta: ¿Qué canción/país obtuvo la mejor posición en un año dado?

    Respuesta: las respuestas deben ser de la forma cancion/pais.

    IMPORTANTE: la solución debe ser única. Además, todas las opciones
    deben haber participado el mismo año.
    """
    def __init__(self, parametros: OperacionesEurovision):
        # Obtenemos un año aleatorio y la mejor clasificación
        pipeline = (
            parametros._restringir_anyo() +
            [
                {"$unwind": "$concursantes"},
                {"$sort": {"concursantes.puesto": 1}},
                {"$group": {
                    "_id": "$anyo",
                    "mejor_concursante": {"$first": "$concursantes"}
                }},
                {"$sample": {"size": 1}}
            ]
        )

        resultado = list(parametros.agregacion(pipeline))
        if not resultado:
            raise ValueError("No se encontró ninguna clasificación válida.")

        mejor = resultado[0]
        mejor_concursante = mejor["mejor_concursante"]

        self._anyo = mejor["_id"]
        self._respuesta = f"{mejor_concursante['cancion']}/{mejor_concursante['pais']}"

        # Opciones incorrectas: otros concursantes del mismo año (diferentes al correcto)
        pipeline_invalidas = [
            {"$match": {"anyo": self._anyo}},
            {"$unwind": "$concursantes"},
            {"$project": {
                "cancion": "$concursantes.cancion",
                "pais": "$concursantes.pais"
            }},
            {"$match": {
                "$expr": {
                    "$ne": [
                        {"$concat": ["$concursantes.cancion", "/", "$concursantes.pais"]},
                        self._respuesta
                    ]
                }
            }},
            {"$sample": {"size": 3}}  # elegimos hasta 3 opciones incorrectas
        ]

        concursantes_invalidos = list(parametros.agregacion(pipeline_invalidas))
        self._opciones_invalidas = [
            f"{item['cancion']}/{item['pais']}" for item in concursantes_invalidos
        ]

    @property
    def pregunta(self) -> str:
        return f"¿Qué canción/país obtuvo la mejor posición en {self._anyo}?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> int:
        return 3


class MejorMediaPuntos(Trivia):
    """
    Pregunta que país ha tenido mejor media de resultados en un periodo determinado.

    IMPORTANTE: la solución debe ser única.
    """
    def __init__(self, parametros: OperacionesEurovision):
        # Obtener el país con mejor media de puntos en un periodo determinado
        pipeline = [
            {"$unwind": "$concursantes"},
            {"$group": {
                "_id": "$concursantes.pais",
                "media_puntos": {"$avg": "$concursantes.puntos"},
                "primer_anyo": {"$min": "$anyo"},
                "ultimo_anyo": {"$max": "$anyo"},
                "total_anyos": {"$addToSet": "$anyo"}
            }},
            {"$project": {
                "media_puntos": 1,
                "anyo_inicial": "$primer_anyo",
                "anyo_final": "$ultimo_anyo",
                "total_anyos": {"$size": "$total_anyos"}
            }},
            {"$sort": {"media_puntos": -1}},
            {"$limit": 1}
        ]
        resultado = list(parametros.agregacion(pipeline))
        if not resultado:
            raise ValueError("No se pudo calcular la mejor media de puntos.")

        mejor_media = resultado[0]
        self._anyo_inicial = mejor_media["anyo_inicial"]
        self._anyo_final = mejor_media["anyo_final"]
        self._respuesta = mejor_media["_id"]

        # Generamos las opciones inválidas: países con medias inferiores
        # Para obtener los países con medias inferiores, usamos el pipeline con una condición
        pipeline_invalidas = [
            {"$unwind": "$concursantes"},
            {"$group": {
                "_id": "$concursantes.pais",
                "media_puntos": {"$avg": "$concursantes.puntos"}
            }},
            {"$project": {"media_puntos": 1}},
            {"$match": {"media_puntos": {"$lt": mejor_media["media_puntos"]}}}
        ]
        resultado_invalidas = list(parametros.agregacion(pipeline_invalidas))
        self._opciones_invalidas = [item["_id"] for item in resultado_invalidas]

    @property
    def pregunta(self) -> str:
        return f"¿Qué país quedó mejor posicionado de media entre los años {self._anyo_inicial} y {self._anyo_final}?"

    @property
    def opciones_invalidas(self) -> List[str]:
        return self._opciones_invalidas

    @property
    def respuesta(self) -> str:
        return self._respuesta

    @property
    def puntuacion(self) -> int:
        return 4
