"""Integración: objetos + funciones puras + eventos.

Equipo: ______________________________   Grupo: ________
"""
from datos import LECTURAS_SIMULADAS      # noqa: F401  (úsalo al crear los sensores)
from eventos import EventBus              # noqa: F401
from funcional import crear_umbral, detectar_alertas   # noqa: F401
from modelo import (Invernadero, LecturaInvalidaError, Riego, SensorHumedad,  # noqa: F401
                    SensorTemperatura, Ventilador)

# TODO RF-EV-3: reglas de alerta (crear_umbral):
#   temperatura -> alerta si pasa de 32 °C      humedad -> alerta si baja de 40 %
REGLAS = {
    "temperatura": crear_umbral(maximo=32),
    "humedad": crear_umbral(minimo=40),
}


def construir_sistema():
   """RF-EV-2 y RF-EV-3. Debe regresar la tupla (invernadero, bus, estado)."""
   invernadero = Invernadero("VerdeNet")
   invernadero.agregar_sensor(
      SensorTemperatura("T1", "Sección A", LECTURAS_SIMULADAS["T1"])
   )
   invernadero.agregar_sensor(
      SensorHumedad("H1", "Sección A", LECTURAS_SIMULADAS["H1"])
   )
   invernadero.agregar_actuador(Ventilador("ventilador"))
   invernadero.agregar_actuador(Riego("riego"))

   bus=EventBus()
   estado = {
      "lecturas": (),
      "alertas": (),
      "errores": 0,
      "log": [],
   }

   def on_tick(numero: int):
      for sensor in invernadero.sensores:
         try:
            lectura = sensor.leer(numero)
         except LecturaInvalidaError as exc:
            bus.publicar(
               "lectura_invalida",
               sensor_id=exc.sensor_id,
               valor=exc.valor,
            )
         else:
            bus.publicar("lectura_nueva", lectura=lectura)

   def on_lectura_nueva_log(lectura):
      estado["log"].append(
        f"[tick {lectura.tick}] {lectura.sensor_id} {lectura.tipo} = {lectura.valor}"
      )

   def on_lectura_nueva_analizar(lectura):
        estado["lecturas"] = estado["lecturas"] + (lectura,)
        anomalias = detectar_alertas((lectura,), REGLAS)
        for anomalia in anomalias:
            bus.publicar("alerta", lectura=anomalia)

   def on_alerta(lectura):
      estado["alertas"] = estado["alertas"] + (lectura,)
      estado["log"].append(
         f"[ALERTA] {lectura.tipo} {lectura.valor} en {lectura.sensor_id}"
      )
      if lectura.tipo == "temperatura":
         mensaje = invernadero.obtener_actuador("ventilador").activar()
         bus.publicar("actuador_cambio", mensaje=mensaje)
      elif lectura.tipo == "humedad":
         mensaje = invernadero.obtener_actuador("riego").activar()
         bus.publicar("actuador_cambio", mensaje=mensaje)

   def on_actuador_cambio(mensaje: str):
      estado["log"].append(f"[ACTUADOR] {mensaje}")

   def on_lectura_invalida(sensor_id: str, valor: float):
      estado["errores"] += 1
      estado["log"].append(f"[ERROR] sensor {sensor_id} reportó {valor}")

   bus.suscribir("tick", on_tick)
   bus.suscribir("lectura_nueva", on_lectura_nueva_log)
   bus.suscribir("lectura_nueva", on_lectura_nueva_analizar)
   bus.suscribir("alerta", on_alerta)
   bus.suscribir("actuador_cambio", on_actuador_cambio)
   bus.suscribir("lectura_invalida", on_lectura_invalida)

   return invernadero, bus, estado