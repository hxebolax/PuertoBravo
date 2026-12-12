"""Lo que el comprobador del editor mira del ámbito de las entradas, los tipos de lugar y los campos que nadie lee
(issues 173, 174 y 176). Lo llama modelo.comprobar."""
import os

from juego import ambito, cifrado, rutas, tipos_lugar
from juego.i18n import tr

from .esquema_ambito import secciones_con_ambito


def repetido(d, clave, vistos):
    """¿Ya hay en el mod una entrada con este identificador y este mismo ámbito? Dos con el mismo id y distinta localidad o
    época no se repiten: cada una vale en su sitio."""
    k = (d.get("id"), ambito.clave(d, clave))
    if k in vistos:
        return True
    vistos.add(k)
    return False


def _extra(d, donde, out):
    """Los campos que el editor no conoce (desempaquetar los guarda en «_extra»): el juego tampoco los lee."""
    if isinstance(d, dict):
        out.extend(f"{donde}.{k}" for k in d.get("_extra", {}))
        for k, v in d.items():
            if k != "_extra":
                _extra(v, f"{donde}.{k}", out)
    elif isinstance(d, list):
        for x in d:
            _extra(x, donde, out)
    return out


def campos_sin_uso(mod, secciones, avisos):
    for clave, titulo, _ in secciones:
        for d in mod.secciones.get(clave, []):
            ident = d.get("id") or d.get("tipo") or d.get("clave") or d.get("nombre") or tr("sin nombre")
            sobran = sorted({x.split(".", 1)[1] for x in _extra(d, "", [])})
            if sobran:
                avisos.append(tr("{titulo}, «{ident}»: el juego no usa {campos}. Lo que pongas ahí no hará nada; si es un error al escribirlo, corrígelo.").format(
                    titulo=titulo, ident=ident, campos=", ".join(sobran)))


def otros_mods(ruta_propia=None):
    """Los otros mods de la carpeta de mods, leídos: [(nombre, datos)]."""
    out = []
    try:
        nombres = sorted(os.listdir(rutas.MODS))
    except OSError:
        return out
    propio = os.path.splitext(os.path.basename(ruta_propia))[0].lower() if ruta_propia else None
    for n in nombres:
        ruta = os.path.join(rutas.MODS, n)
        if not n.lower().endswith((".json", rutas.EXT_MOD)) or os.path.splitext(n)[0].lower() == propio:
            continue                                             # el mismo mod (o su gemelo .json o .pbm) no choca consigo
        try:
            datos = cifrado.leer_json(ruta)
        except (OSError, ValueError):
            continue
        if isinstance(datos, dict):
            out.append((n, datos))
    return out


def choques(mod, secciones, avisos, ruta_propia=None):
    """Entradas sin ámbito con el mismo identificador que otro mod de la carpeta: al cargar los dos, solo vale una."""
    con_ambito = secciones_con_ambito()
    sin_ambito = {}
    for clave, titulo, _ in secciones:
        if clave not in con_ambito:                              # las localidades, las misiones, las carreras... son de cada mod
            continue
        for d in mod.secciones.get(clave, []):
            if d.get("id") and not ambito.tiene(d):
                sin_ambito[(clave, d["id"])] = titulo
    if not sin_ambito:
        return
    for nombre, datos in otros_mods(ruta_propia):
        for (clave, ident), titulo in sin_ambito.items():
            if any(isinstance(x, dict) and x.get("id") == ident and not ambito.tiene(x) for x in datos.get(clave) or []):
                avisos.append(tr("{titulo}, «{ident}»: el mod {otro} también lo cambia para todo el juego, y con los dos activos solo vale el que se carga el último. "
                                 "Si cada uno es de su localidad o su época, ponlo en la pestaña Dónde vale.").format(titulo=titulo, ident=ident, otro=nombre))


def tipos(mod, cat, empaquetar, avisos):
    """Los tipos de lugar del mod: lugares a los que les falta un campo que pide su tipo, o cuyo tipo no vale en su localidad."""
    tabla = [empaquetar("tipo_lugar_mod", e) for e in mod.secciones.get("tipos_lugar", [])]
    tabla += [e for e in cat.base.get("tipos_lugar") or [] if isinstance(e, dict)]
    if not tabla:
        return
    conocidos = tipos_lugar.TIPOS_DE_SERIE | {str(e.get("tipo")) for e in tabla}
    mapas = {}
    for m in list(cat.base.get("mapas") or []) + list(mod.secciones.get("mapas", [])):
        if isinstance(m, dict) and m.get("id"):
            mapas[m["id"]] = {"id": m["id"], "epoca": m.get("epoca"), "perfil": m.get("perfil"), "lugares": []}
    for l in mod.secciones.get("lugares", []):
        lc = empaquetar("lugar", l)
        destino = mapas.get(lc.get("mapa") or "puerto_bravo")
        if destino is not None and lc.get("tipo") in conocidos:
            destino["lugares"].append(lc)
    for m in mod.secciones.get("mapas", []):
        for lc in m.get("lugares", []) or []:
            if isinstance(lc, dict) and lc.get("tipo") in conocidos and m.get("id") in mapas:
                mapas[m["id"]]["lugares"].append(lc)
    avisos.extend(a for a in tipos_lugar.revisar({"tipos_lugar": tabla, "mapas": [m for m in mapas.values() if m["lugares"]]}) if a not in avisos)
