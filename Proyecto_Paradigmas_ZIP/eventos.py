"""Paradigma orientado a eventos: bus de eventos (publicar / suscribir).

Equipo:  Angel Alain Corona Avila\nAxel Yael Cruz Cruz\nGalia Gomez Lopez\nErick Emanuel Romero Mejia  Grupo: A1
"""

class EventBus:
    def __init__(self):
        self._suscriptores: dict[str, list] = {}
        self._historial: list[str] = []

    def suscribir(self, evento: str, manejador):
        if evento not in self._suscriptores:
            self._suscriptores[evento] = []
        self._suscriptores[evento].append(manejador)

    def cancelar(self, evento: str, manejador):
        if evento in self._suscriptores and manejador in self._suscriptores[evento]:
            self._suscriptores[evento].remove(manejador)

    def publicar(self, evento: str, **datos):
        self._historial.append(evento)
        manejadores = list(self._suscriptores.get(evento, []))
        ejecutados = 0
        for manejador in manejadores:
            manejador(**datos)
            ejecutados +=1
        return ejecutados

    @property
    def historial(self):
        return tuple(self._historial)
