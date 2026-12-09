"""Colores, fuentes y conversiones de texto que usa toda la interfaz.

La paleta y las letras son las de los documentos de Propulsión UNAM: en modo oscuro, fondo
negro, texto gris claro y naranja como acento (como el resumen y la presentación); en modo
claro, fondo blanco, texto casi negro y un naranja más oscuro que se lee sobre blanco (como
el resumen claro). Los títulos van en mayúsculas con una letra geométrica, y verde, rojo y
azul son los colores de las áreas del equipo.

Los atributos de `Tema` son los colores del modo en uso. `aplicar(modo)` los cambia; la
ventana se reconstruye después para que todo tome los nuevos.
"""
import json
import os
from tkinter import font as tkfont

import customtkinter as ctk

RECURSOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recursos")
PREFERENCIAS = os.path.join(os.path.expanduser("~"), ".propulsion_unam_gui.json")

PALETAS = {
    "oscuro": dict(
        FONDO="#000000", PANEL="#111111", BARRA="#0A0A0A", CAMPO="#050505",
        BORDE="#262626", BORDE_CAMPO="#3A3A3A",
        TEXTO="#F2F2F2", TEXTO_2="#D0D0D0", TENUE="#A6A6A6", APAGADO="#5A5A5A",
        ACENTO="#F2A33A", ACENTO_CLARO="#F7BE6E", SOBRE_ACENTO="#111111", SELECCION="#2E1F0B",
        AMARILLO="#F5D84A", VERDE="#3DDC4B", ROJO="#E8392B", AZUL="#4C7DF0",
        AZUL_SUAVE="#1D2B55", ROJO_SUAVE="#55201B", PIEZA_OSCURA="#2E2E2E", PIEZA_CLARA="#F2F2F2",
        LOGO="logo.png"),
    "claro": dict(
        FONDO="#FFFFFF", PANEL="#F4F4F2", BARRA="#F4F4F2", CAMPO="#FFFFFF",
        BORDE="#E2E2DF", BORDE_CAMPO="#C4C4C0",
        TEXTO="#1A1A1A", TEXTO_2="#3A3A3A", TENUE="#6B6B6B", APAGADO="#B0B0AC",
        ACENTO="#C8741A", ACENTO_CLARO="#B0630F", SOBRE_ACENTO="#FFFFFF", SELECCION="#F7E6D0",
        AMARILLO="#A67C00", VERDE="#1E8E34", ROJO="#C42E22", AZUL="#2F5FD0",
        AZUL_SUAVE="#D5DEF6", ROJO_SUAVE="#F4D3CF", PIEZA_OSCURA="#3A3A3A", PIEZA_CLARA="#FFFFFF",
        LOGO="logo_negro.png"),
}


class Tema:
    """Colores del modo en uso (se llenan con `aplicar`)."""
    modo = "oscuro"


def aplicar(modo):
    """Pone en `Tema` los colores de un modo ("oscuro" o "claro")."""
    Tema.modo = modo
    for nombre, valor in PALETAS[modo].items():
        setattr(Tema, nombre, valor)
    ctk.set_appearance_mode("dark" if modo == "oscuro" else "light")


def tono(nombre):
    """Color del modo en uso a partir de su nombre ("ROJO", "ACENTO"...). Sirve para las tablas
    de datos que se definen al importar el módulo, antes de saber qué modo hay."""
    return getattr(Tema, nombre)


def modo_guardado():
    try:
        with open(PREFERENCIAS, encoding="utf-8") as archivo:
            modo = json.load(archivo).get("modo")
    except (OSError, ValueError):
        modo = None
    return modo if modo in PALETAS else "oscuro"


def guardar_modo(modo):
    try:
        with open(PREFERENCIAS, "w", encoding="utf-8") as archivo:
            json.dump({"modo": modo}, archivo)
    except OSError:
        pass


for _nombre, _valor in PALETAS["oscuro"].items():   # valores por omisión, antes de aplicar un modo
    setattr(Tema, _nombre, _valor)


# Familias de letra, en orden de preferencia; se elige la primera instalada
_PREFERIDAS = {"texto": ("Inter", "Avenir Next", "Helvetica Neue", "Segoe UI"),
               "titulo": ("Century Gothic", "Poppins", "Futura", "Avenir Next", "Segoe UI"),
               "mono": ("JetBrains Mono", "Menlo", "Consolas", "DejaVu Sans Mono")}
_familias = {uso: None for uso in _PREFERIDAS}


def elegir_familias():
    """Busca las familias de letra disponibles. Necesita que ya exista la ventana."""
    instaladas = set(tkfont.families())
    for uso, candidatas in _PREFERIDAS.items():
        _familias[uso] = next((f for f in candidatas if f in instaladas), None)


def fuente(tam=13, negrita=False, mono=False, titulo=False):
    uso = "mono" if mono else "titulo" if titulo else "texto"
    return ctk.CTkFont(family=_familias[uso], size=tam, weight="bold" if negrita else "normal")


def fuente_tk(tam, mono=False):
    """Fuente para los lienzos de tkinter y las tablas, que no usan CTkFont."""
    return (_familias["mono" if mono else "texto"] or "Helvetica", tam)


def a_texto(valor):
    """Texto de un valor para ponerlo en una casilla (4.0 se muestra como 4)."""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


def a_numero(texto):
    """Convierte el texto de un campo a número; si no lo es, devuelve el texto tal cual."""
    try:
        return float(texto)
    except (TypeError, ValueError):
        return texto


def estado_margen(margen):
    """Texto y color del margen estático (en calibres)."""
    if margen < 1:
        return "inestable", Tema.ROJO
    if margen < 1.5:
        return "marginal", Tema.AMARILLO
    return "estable", Tema.VERDE
