"""Propagación horizontal por las calles y las puertas del mapa.

Las tablas (grupos de la mezcla, ecos, lluvia, suelas, locales que se oyen desde la calle) están en
data/datos/acustica.json. Todos los sonidos que nombran son de serie y vienen en todos los packs. Las señales de
orientación (catalogo_sonidos.es_orientacion) y las de «protegidos» no se tapan, no se apagan con el oído amortiguado
y no bajan en la mezcla: de ellas depende orientarse sin ver."""
import json
import math
import os

from . import rutas
from .mundo import ACERA, B

_DATOS = {}


def datos():
    """Las tablas de acustica.json, leídas una vez."""
    if not _DATOS:
        try:
            with open(os.path.join(rutas.DATOS, "acustica.json"), encoding="utf-8") as f:
                _DATOS.update(json.load(f))
        except (OSError, ValueError):
            pass
    return _DATOS


def protegido(nombre):
    """Una señal de orientación: suena siempre igual, sin acústica ni mezcla que la cambie."""
    from .catalogo_sonidos import es_orientacion
    return es_orientacion(nombre) or nombre in datos().get("protegidos", ())


def grupo_sonoro(nombre, categoria):
    for grupo, prefijos in datos().get("grupos", {}).items():
        if nombre.startswith(tuple(prefijos)):
            return grupo
    return categoria


def eco(sala):
    """(demora en segundos, nivel) del eco de un disparo en ese tipo de sitio, o None."""
    e = datos().get("ecos", {}).get(sala)
    return tuple(e) if e else None


def lluvia(cabina, suelo, bajo_techo=False):
    t = datos().get("lluvia", {})
    if bajo_techo:
        return t.get("bajo_techo", "lluvia_chapa")
    if cabina:
        return t.get("cabina", "lluvia_cabina")
    return t.get("suelo_duro", "lluvia_suelo") if suelo in t.get("suelos_duros", ()) else t.get("suelo_blando", "lluvia_charco")


def suela(tipo):
    s = datos().get("suelas", {})
    return s.get(tipo or "blanda", s.get("blanda", "suela_blanda"))


def fuga_local(lugar):
    """El sonido que sale por la puerta de un local, o None si ese local no se oye desde la calle. Un lugar de los
    datos puede pedir música («musica»: true, como la discoteca) o quitársela («sin_musica»: true)."""
    t = datos().get("fuga_locales", {})
    musical = lugar.tipo in t.get("musica", ()) or lugar.id in t.get("lugares_con_musica", ()) or lugar.get("musica")
    if musical and not lugar.get("sin_musica"):
        return t.get("musica_sonido", "musica_local")
    if musical or lugar.tipo in t.get("charla", ()):
        return t.get("charla_sonido", "charla")
    return None


def pared(mundo, a, b):
    """Primer punto sólido del segmento. Las alturas se resuelven en el llamante."""
    distancia = math.dist(a, b)
    pasos = max(1, math.ceil(distancia / 2.5))
    for i in range(1, pasos):
        t = i / pasos
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if mundo.superficie(x, y) == "pared":
            return x, y
    return None


def trayectoria(mundo, oyente, fuente, coches, altura_oyente=0., altura_fuente=0.):
    """Punto aparente, ganancia directa y cantidad de filtrado."""
    d = math.dist(oyente, fuente)
    if d < 1 or mundo.tipo == "mar":
        return fuente, 1., 0.
    obstaculo = pared(mundo, oyente, fuente)
    if obstaculo:
        i, j = mundo.bloque(*obstaculo)
        esquinas = [(x, y) for x in (i * B + ACERA, (i + 1) * B - ACERA)
                    for y in (j * B + ACERA, (j + 1) * B - ACERA)]
        for esquina in sorted(esquinas, key=lambda p: math.dist(oyente, p) + math.dist(p, fuente)):
            longitud = math.dist(oyente, esquina) + math.dist(esquina, fuente)
            if longitud < d + 55 and not pared(mundo, oyente, esquina) and not pared(mundo, esquina, fuente):
                return esquina, .62 * d / max(d, longitud), .55
        return fuente, .24, .82
    dx, dy = fuente[0] - oyente[0], fuente[1] - oyente[1]
    cobertura = 0.
    for x, y in coches:
        t = ((x - oyente[0]) * dx + (y - oyente[1]) * dy) / (d * d)
        if not 1.8 < t * d < d - 1.8 or altura_oyente + t * (altura_fuente - altura_oyente) > 1.5:
            continue
        lateral = math.hypot(x - oyente[0] - t * dx, y - oyente[1] - t * dy)
        # Aproximación conservadora de la carrocería: borde suave dentro de su anchura.
        cobertura = max(cobertura, min(1., (.95 - lateral) / .55))
    return fuente, 1. - .32 * cobertura, .5 * cobertura


def imagen_fachada(mundo, origen):
    """Fuente virtual reflejada por la fachada cercana al disparo."""
    x, y = origen
    for distancia in (3, 6, 10, 16, 24):
        for dx, dy in ((distancia, 0), (-distancia, 0), (0, distancia), (0, -distancia)):
            if mundo.superficie(x + dx, y + dy) == "pared":
                return x + 2 * dx, y + 2 * dy
    return origen
