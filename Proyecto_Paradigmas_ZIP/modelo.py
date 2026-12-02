"""Paradigma orientado a objetos: modelo del invernadero VerdeNet.

Equipo: Angel Alain Corona Avila\nAxel Yael Cruz Cruz\nGalia Gomez Lopez\nErick Emanuel Romero Mejia  Grupo: A1
"""
from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass


# ---------------------------------------------------------------- excepciones
# RF-OO-5: jerarquía de excepciones propias del proyecto.
class ErrorVerdeNet(Exception):
    """Raíz de las excepciones del proyecto."""


class LecturaInvalidaError(ErrorVerdeNet):
    """Se lanza cuando un sensor recibe o produce un valor fuera de rango."""

    def __init__(self, sensor_id: str, valor: float) -> None:
        self.sensor_id = sensor_id
        self.valor = valor
        super().__init__(f"Lectura inválida en {sensor_id}: {valor}")


class SensorNoEncontradoError(ErrorVerdeNet):
    """Se lanza cuando se busca un sensor que no existe."""

    def __init__(self, sensor_id: str) -> None:
        self.sensor_id = sensor_id
        super().__init__(f"No existe el sensor {sensor_id}")


class ActuadorNoEncontradoError(ErrorVerdeNet):
    """Se lanza cuando se busca un actuador que no existe."""

    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        super().__init__(f"No existe el actuador {nombre}")


# -------------------------------------------------------------------- lectura
# RF-OO-1: una Lectura es un dato inmutable (frozen=True).
@dataclass(frozen=True)
class Lectura:
    sensor_id: str
    tipo: str
    valor: float
    tick: int


# --------------------------------------------------------------------- sensores
# RF-OO-2: Sensor es una clase ABSTRACTA (no se puede instanciar).
class Sensor(ABC):
    TIPO: str = "generico"
    UNIDAD: str = ""

    def __init__(
        self,
        sensor_id: str,
        ubicacion: str,
        valores: Iterable[float],
    ) -> None:
        self.sensor_id = sensor_id          # público
        self.ubicacion = ubicacion          # público
        self._valores = iter(valores)       # privado: valores simulados
        self._ultimo: float | None = None   # privado: último valor válido

    @property
    def ultimo(self) -> float | None:
        """Último valor leído válido (solo lectura)."""
        return self._ultimo

    @abstractmethod
    def validar(self, valor: float) -> float:
        """Valida `valor` y regresa el valor normalizado.

        Debe lanzar LecturaInvalidaError si el valor está fuera de rango.
        """

    def leer(self, tick: int) -> Lectura:
        valor_crudo = next(self._valores)
        valor_valido = self.validar(valor_crudo)   # si falla, _ultimo no cambia
        self._ultimo = valor_valido
        return Lectura(
            sensor_id=self.sensor_id,
            tipo=self.TIPO,
            valor=valor_valido,
            tick=tick,
        )

    def __str__(self) -> str:
        return f"Sensor {self.TIPO} {self.sensor_id} ({self.ubicacion})"


# RF-OO-3: SensorTemperatura (válido entre -40 y 60 °C).
class SensorTemperatura(Sensor):
    TIPO: str = "temperatura"
    UNIDAD: str = "°C"

    def validar(self, valor: float) -> float:
        val = float(valor)
        if not (-40.0 <= val <= 60.0):
            raise LecturaInvalidaError(self.sensor_id, valor)
        return val


# RF-OO-3: SensorHumedad (válido entre 0 y 100 %).
class SensorHumedad(Sensor):
    TIPO: str = "humedad"
    UNIDAD: str = "%"

    def validar(self, valor: float) -> float:
        val = float(valor)
        if not (0.0 <= val <= 100.0):
            raise LecturaInvalidaError(self.sensor_id, valor)
        return val

#RF-00-8 SensorLuz
class SensorLuz(Sensor):
    TIPO: str = "luz"
    UNIDAD: str = "lux"

    def validar (self, valor: float) -> float:
        val = float(valor)
        if not (0.0 <= val <= 10000.0):
            raise LecturaInvalidaError(self.sensor_id, valor)
        return val
# ------------------------------------------------------------------ actuadores
# RF-OO-4: Actuador con estado privado y propiedad de solo lectura `encendido`.
class Actuador:
    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        self._encendido: bool = False

    @property
    def encendido(self) -> bool:
        return self._encendido

    def activar(self) -> str:
        self._encendido = True
        return f"{self.nombre} encendido"

    def desactivar(self) -> str:
        self._encendido = False
        return f"{self.nombre} apagado"


# RF-OO-4: las subclases sobreescriben activar() usando super().
class Ventilador(Actuador):
    def activar(self) -> str:
        return f"{super().activar()} (ventilando)"


class Riego(Actuador):
    def activar(self) -> str:
        return f"{super().activar()} (regando)"


# ----------------------------------------------------------------- invernadero
# RF-OO-6: Invernadero (composición): tiene sensores y actuadores.
class Invernadero:
    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        self._sensores: dict[str, Sensor] = {}
        self._actuadores: dict[str, Actuador] = {}

    def agregar_sensor(self, sensor: Sensor) -> None:
        self._sensores[sensor.sensor_id] = sensor

    def agregar_actuador(self, actuador: Actuador) -> None:
        self._actuadores[actuador.nombre] = actuador

    def obtener_sensor(self, sensor_id: str) -> Sensor:
        if sensor_id not in self._sensores:
            raise SensorNoEncontradoError(sensor_id)
        return self._sensores[sensor_id]

    def obtener_actuador(self, nombre: str) -> Actuador:
        if nombre not in self._actuadores:
            raise ActuadorNoEncontradoError(nombre)
        return self._actuadores[nombre]

    @property
    def sensores(self) -> tuple[Sensor, ...]:
        """Sensores en el orden en que se agregaron (tupla)."""
        return tuple(self._sensores.values())

    def __repr__(self) -> str:
        return f"Invernadero('{self.nombre}', sensores={len(self._sensores)})"
