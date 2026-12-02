"""Paradigma funcional: análisis de lecturas con funciones PURAS.

Reglas: sin variables globales, sin modificar los argumentos, sin print().
Equipo: Angel Alain Corona Avila - Axel Yael Cruz Cruz - Galia Gomez Lopez - Erick Emanuel Romero Mejia   Grupo: A1
"""
from dataclasses import replace
from functools import reduce
from functools import partial #Utilizado para el requerimiento RF-FP-8


def solo_tipo(tipo, lecturas):
    return tuple(filter(lambda lec: lec.tipo == tipo, lecturas))

def valores(lecturas):
    return tuple(map(lambda lec: lec.valor, lecturas))

def promedio(numeros):
    lista = tuple(numeros)
    if len(lista) == 0:
        return 0.0
    suma = reduce(lambda acc, n: acc + n, lista)
    return suma / len(lista)

def crear_umbral(minimo=None, maximo=None):
    def dentro_de_rango(valor):
        if minimo is not None and valor < minimo:
            return True
        if maximo is not None and valor > maximo:
            return True
        return False
    return dentro_de_rango

def detectar_alertas(lecturas, reglas):
    return tuple(
        l for l in lecturas 
        if l.tipo in reglas and reglas[l.tipo](l.valor)
    )
    
def componer(*funciones):
    def aplicada(dato):
        actual = dato
        for funcion in funciones:
            actual = funcion(actual)
        return actual
    return aplicada

def a_fahrenheit(celsius):
    return celsius * 9/5 + 32

def lecturas_en_fahrenheit(lecturas):
    return tuple(
        replace(lec, valor=a_fahrenheit(lec.valor)) if lec.tipo == "temperatura" else lec 
                for lec in lecturas)

def resumen_por_tipo(lecturas):
    tipos = sorted({n.tipo for n in lecturas})
    resumen = {}
    
    for tipo in tipos:
        val = tuple(n.valor for n in lecturas if n.tipo == tipo)
        total = sum(val)
        resumen[tipo] = {
            "n": len(val),
            "promedio": round(total / len(val) if val else 0.0, 2),
            "minimo": min(val),
            "maximo": max(val),
        }
    return resumen

#RF-FP-08
#la funcion solo tipo espera dos argumentos, con partial se "congela" el primero (tipo) y crea una función que solo crea el segundo (lecturas)
#componer encadena funciones de izq. a der. Por lo que partial devuelve una tupla solo con lecturas, valores recibe la tupla y regresa una tupla con float
#promedio recibe esa tupla y regresa el promedio o 0.0
#No modifica "lecturas"
def promedio_de(tipo):
    return componer(partial(solo_tipo, tipo), valores, promedio)



