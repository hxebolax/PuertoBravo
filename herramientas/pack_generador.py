"""Monta el pack de sonidos «Salitre» con GeneradorSonidos (el programa sonido.exe ya compilado): cada sonido del
juego sale de una receta, sin grabaciones ni sonidos del juego.

    python herramientas\\pack_generador.py ia CARPETA            genera con IA (Stable Audio Open) las piezas realistas
                                                                 que faltan, en CARPETA\\ia. Solo la primera vez: tarda
    python herramientas\\pack_generador.py recetas CARPETA       comprueba las recetas y escribe CARPETA\\lote.json
    python herramientas\\pack_generador.py renderizar CARPETA    convierte el lote en WAV, en CARPETA\\wav
    .venv\\Scripts\\python.exe herramientas\\pack_generador.py montar CARPETA DESTINO
                                                                 pasa los WAV a FLAC en DESTINO, con pack.json y CREDITOS.txt

El programa se busca en D:\\Antigravity\\GeneradorSonidos\\build\\GeneradorSonidos\\sonido.exe, o en la variable de
entorno GENERADOR_SONIDOS.

Las recetas siguen la lógica del juego. Lo que orienta son señales cortas y estables de láminas (glockenspiel, marimba,
kalimba). Lo bueno sube y lo malo baja. Lo que va en pareja (entrar y salir, sube y baja) es la imagen de su contrario.
Los menús son de madera. Los objetos suenan a lo que son, con los generadores físicos del programa o, si el programa no
los tiene, con Stable Audio Open (licencia Stability AI Community, uso comercial permitido). Los bucles duran lo que el
juego repite y empalman sin costura.
"""
import json
import os
import subprocess
import sys
import zlib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

EXE = os.environ.get("GENERADOR_SONIDOS", r"D:\Antigravity\GeneradorSonidos\build\GeneradorSonidos\sonido.exe")
NOMBRE_PACK = "Salitre"


# ------------------------------------------------------------------ piezas de las recetas
def _comunes(d, t=0.0, db=0.0, fx=None, pan=None, semitonos=None, dmax=None, rep=None, cada=None, fe=None, fs=None):
    if t:
        d["inicio"] = t
    if db:
        d["volumen_db"] = db
    if pan is not None:
        d["pan"] = pan
    if semitonos is not None:
        d["tono"] = semitonos
    if dmax is not None:
        d["duracion_max"] = dmax
    if rep is not None:
        d["repetir"], d["cada"] = rep, cada
    if fe is not None:
        d["fundido_entrada"] = fe
    if fs is not None:
        d["fundido_salida"] = fs
    if fx:
        d["efectos"] = list(fx)
    return d


def S(nombre, t=0.0, db=0.0, fx=None, pan=None, semitonos=None, dmax=None, rep=None, cada=None, fe=None, fs=None, **params):
    """Un generador del catálogo. «tono» y los demás parámetros van al generador; semitonos desplaza la capa."""
    return _comunes({"tipo": "sonido", "nombre": nombre, "params": params}, t, db, fx, pan, semitonos, dmax, rep, cada, fe, fs)


def N(inst, notas, dur=0.5, t=0.0, f=0.7, db=0.0, fx=None, dmax=None, fs=None, **params):
    """Una nota o un acorde («[C4 E4 G4]») con un instrumento."""
    return _comunes({"tipo": "nota", "instrumento": inst, "notas": notas, "duracion": dur, "fuerza": f, "params": params},
                    t, db, fx, dmax=dmax, fs=fs)


def Q(inst, notas, t=0.0, db=0.0, fx=None, **params):
    """Una melodía: «nota:duración» separadas por espacios."""
    return _comunes({"tipo": "secuencia", "instrumento": inst, "notas": notas, "params": params}, t, db, fx)


def P(nombre, pasos, paso, t=0.0, db=0.0, fx=None, **params):
    """Percusión por pasos."""
    return _comunes({"tipo": "patron", "nombre": nombre, "pasos": pasos, "paso": paso, "params": params}, t, db, fx)


def A(clave, t=0.0, db=0.0, fx=None, dmax=None, fe=None, fs=None, semitonos=None):
    """Una pieza hecha con IA (está en CARPETA\\ia; la ruta se completa al escribir el lote)."""
    assert clave in IA, clave
    return _comunes({"tipo": "archivo", "ruta": "@ia/" + clave + ".wav"}, t, db, fx, semitonos=semitonos, dmax=dmax, fe=fe, fs=fs)


def rev(espacio="habitacion", mezcla=0.2):
    return f"reverberacion:espacio={espacio},mezcla={mezcla}"


def lp(corte):
    return f"paso_bajo:corte={corte}"


def hp(corte):
    return f"paso_alto:corte={corte}"


def lejos(metros=200, entorno="ciudad"):
    return f"distancia:metros={metros},entorno={entorno}"


# ------------------------------------------------------------------ las piezas de IA (Stable Audio Open)
NEGATIVO = "Low quality, distorted, noise, music, speech, talking, singing."
NEGATIVO_GENTE = "Low quality, distorted, music, singing."
IA = {}


def ia(clave, descripcion, duracion, gente=False):
    assert clave not in IA, clave
    IA[clave] = {"descripcion": descripcion, "duracion": duracion, "negativo": NEGATIVO_GENTE if gente else NEGATIVO,
                 "semilla": zlib.crc32(clave.encode()) % 100000, "corto": duracion <= 8}


ia("freir", "bacon sizzling and crackling in a hot frying pan, close-up, kitchen foley", 6)
ia("espray", "spray paint can shaken with the ball rattling, then spraying paint, close-up foley", 4)
ia("esposas", "metal handcuffs ratcheting closed on a wrist, metallic clicks, close-up foley", 3)
ia("proyector", "old film projector running, steady mechanical clatter of the reels, small room", 8)
ia("maquina_escribir", "vintage typewriter typing fast, keys striking paper, office", 8)
ia("tragaperras", "casino slot machine reels spinning, electronic jingle and coins paying out", 6)
ia("cortar", "knife chopping vegetables quickly on a wooden cutting board, kitchen foley, close-up", 4)
ia("pastillas", "plastic pill bottle shaken, pills rattling inside, close-up foley", 2)
ia("regalo", "gift wrapping paper torn open quickly, close-up foley", 2)
ia("gasolina", "gas station fuel nozzle pumping gasoline into a car tank, liquid flowing, then click", 4)
ia("olfatear", "dog sniffing the ground quickly, close-up", 2)
ia("nevera", "refrigerator door opened, rubber seal unsticking, bottles clinking inside, fridge hum", 3)
ia("morder", "person biting and chewing a crisp apple, close-up foley", 2)
ia("rodar", "car tires rolling on asphalt, steady road noise heard from inside the car, no engine", 10)
ia("tranvia", "electric tram running on city rails, steady electric motor whine and wheels on tracks", 10)
ia("tren", "inside a moving train, steady rhythmic clickety clack of the wheels on the rails", 10)
ia("avion", "airplane cabin interior during flight, steady jet engine drone and air", 10)
ia("restaurante", "busy restaurant kitchen, pans sizzling, plates and cutlery clattering", 10)
ia("gimnasio", "gym interior, weights clanking on racks, dumbbells dropped on rubber floor", 10)
ia("taller", "car repair garage, pneumatic impact wrench bursts, metal tools dropped on concrete", 10)
ia("mina", "pickaxe striking rock inside a mine tunnel, echo, falling pebbles", 8)
ia("almacen", "warehouse loading dock, forklift reversing beeps, wooden pallets dropped", 10)
ia("perrera", "animal shelter, several dogs barking in kennels, echo", 10)
ia("panico", "crowd of people screaming and running away in panic on a city street", 6, gente=True)
ia("gentio", "busy pedestrian street, many people walking and chatting, outdoors walla", 12, gente=True)
ia("amb_ciudad", "city street ambience, distant traffic, a far car horn, pedestrians walking", 14, gente=True)
ia("amb_residencial", "quiet residential neighborhood in the morning, birds chirping, distant dog, light breeze", 14)
ia("amb_industrial", "industrial area ambience, distant factory machinery hum, metal clanks far away", 12)
ia("amb_parque", "city park ambience, many birds singing in the trees, leaves rustling, gentle wind", 14)
ia("amb_playa", "waves gently breaking on a sandy beach, calm sea, distant seagulls", 14)
ia("amb_puerto", "harbor ambience, water lapping against moored boats, creaking ropes, seagulls, distant ship horn", 14)
ia("amb_mar", "open sea ambience, big waves and strong wind heard from the deck of a boat", 14)
ia("amb_campo", "countryside ambience, birds singing, insects buzzing, a cow mooing far away", 14)
ia("amb_montana", "high mountain ambience, cold wind gusting over rocks", 14)
ia("amb_noche", "warm summer night outdoors, crickets chirping, a distant owl", 12)
ia("lluvia", "steady rain falling on a city street, water dripping from gutters", 10)
ia("trueno", "loud thunder clap followed by a long rolling rumble, outdoors", 6)
ia("viento_playa", "strong wind blowing on an empty beach, gusts and sand", 12)
ia("choque", "car crash, heavy metal crunching and glass shattering", 3)
ia("pinchazo", "car tire blowout bang followed by air hissing out", 3)
ia("celda", "prison cell door of heavy metal bars slammed shut, lock clank, echo in a corridor", 3)
ia("prision", "prison corridor ambience, distant heavy metal doors closing, keys jingling, echo", 10)
ia("puerta_coche", "car door closing firmly, close-up", 2)
ia("carrete", "fishing reel winding quickly, ratchet clicking", 2)
ia("lanzar_cana", "fishing rod cast whoosh with line spinning out of the reel", 2)
ia("dados", "two dice thrown and rolling on a wooden table", 2)
ia("ruleta", "casino roulette wheel spinning, ball rattling and bouncing until it stops", 4)
ia("copa", "pouring a drink into a glass with ice cubes", 2)
ia("plato", "ceramic plate placed on a wooden table, cutlery set down beside it", 2)
ia("embarcadero", "water lapping against a wooden pier, old planks creaking", 10)
ia("estacion", "bus station, bus air brakes hissing, diesel engine idling, echo", 10)
ia("fumar", "lighter flicked, then a long inhale and a slow exhale of smoke, close-up", 4)


# ------------------------------------------------------------------ las recetas
RECETAS = {}

# Lo que dura como mucho cada sonido (segundos): las láminas resuenan, y una señal que se repite tiene que acabar antes
# de la siguiente. Se corta con un fundido corto.
CORTES = {
    "baliza": 0.4, "baliza_destino": 0.55, "llegada": 0.9, "cruce": 0.4, "tono_pared": 0.16, "tono_libre": 0.09,
    "semaforo_rojo": 0.55, "semaforo_verde": 0.45, "tono_objetivo": 0.08, "tono_apuntado": 0.05, "tono_altitud": 0.13,
    "simon_0": 0.5, "simon_1": 0.5, "simon_2": 0.5, "simon_3": 0.5, "amigo_entra": 0.9, "amigo_sale": 0.9,
    "animo_sube": 0.6, "animo_baja": 0.7, "chat_accion": 0.5, "chat_personaje": 0.8, "precio_ganga": 0.55, "precio_escasez": 0.55,
    "nivel": 1.2, "curar": 1.2, "diana_ok": 0.45, "claxon_bici": 1.0, "choque_leve": 0.6, "bolsa": 0.6,
    "puerta_entrar": 1.3, "puerta_salir": 1.2, "buho": 2.0, "disparo_rifle": 1.5, "disparo_silenciado": 0.4,
    "evento": 0.8, "fama": 0.8, "afinidad_sube": 1.3, "afinidad_baja": 1.6, "prestigio": 0.9, "estrella_sube": 0.5,
    "estrella_baja": 0.8, "policia_perdida": 1.5, "ascenso": 1.5, "reserva": 0.8, "disparo_escopeta": 1.0, "sirena_barco": 2.2, "tren_silbato": 1.8,
}


# Generadores de sonido continuo: en un bucle se empalman con fundido cruzado (ver r).
CONTINUOS = {"motor_coche", "moto", "camion_diesel", "barco_motor", "helicoptero", "avion_helice", "bicicleta", "bajo_el_agua",
             "rio", "fuente", "trafico", "hoguera", "olas_mar", "multitud_murmullo", "engranajes", "motor_electrico",
             "coche_arrancar", "tren", "destello"}


def r(nombre, capas, fx=None, dur=None, mono=True):
    """Una receta. Con dur y si el juego lo repite, el sonido empalma sin costura: dur es lo que dura la vuelta."""
    from juego import sintesis
    assert nombre not in RECETAS, nombre
    spec = {"salida": f"wav/{nombre}.wav", "titulo": nombre, "semilla": zlib.crc32(nombre.encode()) % 100000,
            "sr": 48000, "capas": capas, "normalizar": -1.0}
    if dur is not None:
        spec["duracion"] = dur
    if sintesis.es_bucle(nombre):
        assert dur is not None, f"{nombre} se repite en el juego: necesita su duración"
        spec["bucle"] = True
        # El programa empalma sumando al principio lo que suena pasado el final. Una capa continua (un motor, agua,
        # una pieza de IA) se corta en dur + x con fundidos de x a la entrada y a la salida: la suma es un fundido
        # cruzado y la costura no se oye. Las capas de golpes sueltos se dejan como están.
        x = round(min(0.3, dur * 0.25), 3)
        for c in capas:
            continua = c["tipo"] == "archivo" or (c["tipo"] == "sonido" and c["nombre"] in CONTINUOS)
            if continua and not c.get("inicio"):
                c["duracion_max"], c["fundido_entrada"], c["fundido_salida"] = dur + x, x, x
    spec["mono" if mono else "estereo"] = True
    cadena = list(fx or [])
    if nombre in CORTES:
        c = CORTES[nombre]
        cadena += [f"recortar:inicio=0,duracion={c}", f"fundido:entrada=0,salida={round(min(0.25, c / 3), 3)}"]
    if cadena:
        spec["efectos"] = cadena
    RECETAS[nombre] = spec


# ================================================================== orientación: láminas cortas y estables
r("baliza", [N("glockenspiel", "A6", 0.3, f=0.6), S("tick", estilo="cristal", tono=0.8, db=-12)])
r("baliza_destino", [Q("glockenspiel", "A6:0.08 E7:0.3"), S("tick", estilo="cristal", tono=0.85, db=-12)])
r("llegada", [Q("glockenspiel", "A5:0.08 C#6:0.08 E6:0.08 A6:0.5")], fx=[rev("sala", 0.2)])
r("cruce", [Q("xilofono", "A5:0.06 C#6:0.25")])
r("radar", [S("tick", estilo="digital", tono=0.55, duracion=0.05)])
r("tono_pared", [N("marimba", "F4", 0.15, f=0.8)])
r("tono_libre", [N("marimba", "C6", 0.07, f=0.6)])
r("semaforo_tic", [S("clic", estilo="metalico", tono=0.8, duracion=0.03)])
r("semaforo_pio", [Q("flauta", "E7:0.04 C7:0.05")])
r("semaforo_rojo", [Q("marimba", "C5:0.11 G4:0.35")])
r("semaforo_verde", [Q("marimba", "G5:0.08 D6:0.28")])
r("cursor_mapa", [S("desplazar", estilo="madera", tono=0.5, duracion=0.04)])
r("sonar", [S("foco", estilo="cristal", tono=0.85, duracion=0.05)])
r("bordillo", [S("impacto", material="goma", forma="irregular", tamano=0.6, fuerza=0.8, duracion=0.12),
               S("golpe_piedra", tamano=0.3, fuerza=0.5, arenilla=0.2, db=-6)])
r("loc_mision", [N("vibrafono", "E5", 0.5, f=0.6), N("vibrafono", "B5", 0.5, t=0.75, f=0.5)], dur=1.5)
r("loc_objeto", [S("destello", densidad=0.4, duracion=0.8, tono=0.7, db=-3), S("tick", estilo="cristal", tono=0.9, db=-10)], dur=1.2)
r("loc_casete", [Q("caja_musica", "C6:0.4 E6:0.4 G6:0.4 E6:0.4")], dur=1.6)
r("loc_vehiculo", [S("motor_coche", rpm=750, cilindros=4, carga=0.1, duracion=2.0, db=-8),
                   N("sinte_fm", "A6", 0.06, t=0.2, f=0.6), N("sinte_fm", "A6", 0.06, t=0.34, f=0.6)], dur=1.8)
r("loc_lugar", [N("kalimba", "D5", 0.6, f=0.6), N("kalimba", "A5", 0.6, t=1.0, f=0.5)], dur=2.0)

# ================================================================== los lugares: cada tipo, su firma (bucles)
r("puerta_entrar", [S("puerta_madera", accion="abrir", chirrido=0.2, tamano=0.5, velocidad=0.6, espacio="habitacion"),
                    S("campanilla", sacudidas=1, cascabeles=0.6, t=0.15, db=-6)])
r("puerta_salir", [S("campanilla", sacudidas=1, cascabeles=0.6, db=-6),
                   S("puerta_madera", accion="cerrar", chirrido=0.2, tamano=0.5, velocidad=0.6, espacio="habitacion", t=0.2)])
r("lugar_academia", [Q("xilofono", "C5:0.25 E5:0.25 G5:0.5"), S("pasar_pagina", velocidad=0.5, t=1.7, db=-4)], fx=[rev("sala", 0.2)], dur=3.5)
r("lugar_aeropuerto", [Q("vibrafono", "G5:0.45 E5:0.45 C5:0.9")], fx=[rev("estadio", 0.3)], dur=3.0)
r("lugar_armeria", [S("amartillar", arma="revolver"), S("escopeta_bombeo", velocidad=0.6, t=1.3, db=-3)], dur=2.6)
r("lugar_banco", [S("aviso", estilo="digital", tono=0.6, repeticiones=2, duracion=0.3),
                  S("impresora", tipo="laser", duracion=2.0, dmax=1.0, fs=0.2, t=0.9, db=-8)], dur=2.4)
r("lugar_bar", [P("bombo", "x---x---x---x---", 0.125), Q("bajo_electrico", "A1:0.25 A1:0.25 C2:0.25 E2:0.25 A1:0.25 A1:0.25 G1:0.25 E1:0.25", db=-3)],
  fx=["tras_pared:grosor=0.6"], dur=2.0)
r("lugar_boya", [S("olas_mar", fuerza=0.3, duracion=8, db=-6), N("campanas_tubulares", "D5", 2.0, t=0.4, f=0.5, db=-4)],
  fx=[rev("exterior", 0.25)], dur=3.5)
r("lugar_casa", [S("reloj_tic_tac", tipo="pie", duracion=4.0, volumen_caja=0.7)], fx=[rev("salon", 0.15)], dur=4.0)
r("lugar_casino", [A("tragaperras", dmax=2.6, fs=0.3)], dur=2.4)
r("lugar_cine", [A("proyector")], dur=1.92)
r("lugar_club", [P("bombo_909", "x---x---x---x---", 0.1225), P("charles_abierto", "--x---x---x---x-", 0.1225, db=-12)],
  fx=["tras_pared:grosor=0.5"], dur=1.96)
r("lugar_comida", [A("restaurante")], dur=1.94)
r("lugar_comisaria", [S("telefono_suena", tipo="fijo", duracion=2.0, dmax=1.5, fs=0.2, db=-4),
                      S("interferencia", duracion=0.4, intensidad=0.5, t=2.0, db=-8, fx=["radio:ruido=0.1,saturacion=4"])],
  fx=[rev("pasillo", 0.15)], dur=3.0)
r("lugar_contacto", [Q("piano_electrico", "D4:0.3 F4:0.3 A4:0.6")], fx=[rev("habitacion", 0.2)], dur=1.5)
r("lugar_embarcadero", [A("embarcadero")], dur=3.8)
r("lugar_empleo", [S("teclado_ordenador", tipo="membrana", velocidad=0.6, duracion=1.2, db=-4),
                   S("aviso", estilo="cristal", tono=0.6, t=1.8, db=-4)], fx=[rev("sala", 0.15)], dur=3.0)
r("lugar_estacion", [A("estacion")], dur=4.0)
r("lugar_fuente", [S("fuente", tamano=0.5, duracion=8)], dur=2.94)
r("lugar_generico", [N("arpa", "G4", 0.8, f=0.6), N("arpa", "D5", 0.8, t=1.0, f=0.5)], dur=2.0)
r("lugar_gimnasio", [A("gimnasio")], dur=3.0)
r("lugar_helipuerto", [S("helicoptero", palas=4, maniobra=0.2, distancia_m=120, duracion=5, db=-3),
                       S("aviso", estilo="digital", tono=0.45, t=1.5, db=-8)], dur=3.0)
r("lugar_hospital", [S("aviso", estilo="suave", tono=0.75, duracion=0.15)], dur=1.0)
r("lugar_iglesia", [N("organo_iglesia", "[C3 G3 C4 E4]", 3.0, f=0.5, registro="flautado", fs=0.6)], fx=[rev("iglesia", 0.3)], dur=3.5)
r("lugar_mina", [A("mina")], dur=3.0)
r("lugar_ong", [S("golpe_carton", tamano=0.6, fuerza=0.6, contenido="objetos", t=0.05), S("golpe_carton", tamano=0.4, fuerza=0.4, contenido="papeles", t=1.1),
                S("multitud_murmullo", personas=8, animacion=0.4, lugar="sala", duracion=5, db=-14)], dur=3.0)
r("lugar_periodico", [A("maquina_escribir")], dur=2.0)
r("lugar_prision", [A("prision")], dur=4.0)
r("lugar_protectora", [A("perrera")], dur=4.0)
r("lugar_proveedor", [A("almacen")], dur=3.5)
r("lugar_rio", [S("rio", caudal=0.5, duracion=8)], dur=3.8)
r("lugar_salida", [S("trafico", densidad=0.6, distancia=0.2, bocinas=0.1, duracion=8)], dur=3.0)
r("lugar_taller", [A("taller")], dur=3.0)
r("lugar_taxi", [S("claxon", tipo="coche", duracion=0.15, veces=2), S("motor_coche", rpm=800, carga=0.1, duracion=3, db=-14)],
  fx=[rev("ciudad", 0.15)], dur=2.5)
r("lugar_tienda", [S("timbre_puerta", tipo="campanilla")], fx=[rev("habitacion", 0.15)], dur=3.2)
r("lugar_tranvia", [S("bicicleta", accion="timbre", semitonos=-8), S("autobus_frenos_aire", accion="puertas", intensidad=0.5, t=1.0, db=-6)], dur=2.4)
r("lugar_tren", [S("tren", tipo="pasajeros", velocidad=0.1, duracion=4, db=-4), S("autobus_frenos_aire", accion="soltar_freno", intensidad=0.5, t=1.3, db=-8)], dur=2.4)

# ================================================================== a pie
for k in (0, 1):
    r(f"paso_acera{k}", [S("paso", superficie="baldosa", calzado="zapato", peso=0.45)])
    r(f"paso_calzada{k}", [S("paso", superficie="hormigon", calzado="zapato", peso=0.55, fx=[lp(2600)])])
    r(f"paso_hierba{k}", [S("paso", superficie="hierba", calzado="zapato", peso=0.5)])
    r(f"paso_arena{k}", [S("paso", superficie="arena", calzado="zapato", peso=0.5)])
    r(f"paso_muelle{k}", [S("paso", superficie="madera", calzado="bota", peso=0.55)])
    r(f"paso_plaza{k}", [S("paso", superficie="piedra", calzado="zapato", peso=0.4, sala="exterior")])
    r(f"paso_via{k}", [S("paso", superficie="grava", calzado="bota", peso=0.5), S("golpe_metal", forma="barra", tamano=0.2, fuerza=0.2, duracion=0.2, db=-16)])
r("choque_pared", [S("golpe_piedra", tamano=0.5, fuerza=0.6, arenilla=0.1, dmax=0.18, fs=0.05)])
r("agacharse", [S("ropa_movimiento", tela="vaqueros", intensidad=0.6, duracion=0.25, movimientos=1),
                S("paso", superficie="hormigon", peso=0.2, t=0.12, db=-10)])
r("levantarse", [S("paso", superficie="hormigon", peso=0.2, db=-10),
                 S("ropa_movimiento", tela="vaqueros", intensidad=0.5, duracion=0.25, movimientos=1, t=0.05)])
r("salpicadura", [S("salpicadura", tamano=0.5)])
r("brazada", [S("nadar", estilo="braza", ritmo=0.5, duracion=2.0, dmax=0.6, fs=0.15)])
r("bajo_agua", [S("bajo_el_agua", profundidad=0.4, duracion=8)], dur=3.0)

# ================================================================== conducir: motores (bucles) y lo que pasa al volante
r("motor_coche", [S("motor_coche", rpm=900, cilindros=4, carga=0.3, escape="normal", duracion=2.0)], dur=1.0)
r("motor_deportivo", [S("motor_coche", rpm=1100, cilindros=8, carga=0.5, escape="deportivo", duracion=2.0)], dur=1.0)
r("motor_moto", [S("moto", tipo="deportiva", accion="ralenti", duracion=2.0)], dur=1.0)
r("motor_camion", [S("camion_diesel", accion="ralenti", carga=0.6, duracion=2.0)], dur=1.0)
r("motor_furgoneta", [S("motor_coche", rpm=720, cilindros=5, carga=0.6, escape="normal", turbo=True, duracion=2.0)], dur=1.0)
r("motor_tractor", [S("motor_coche", rpm=650, cilindros=2, carga=0.7, escape="directo", duracion=2.0)], dur=1.0)
r("motor_bici", [S("bicicleta", accion="pedalear", velocidad=0.5, duracion=2.0), S("engranajes", velocidad=0.6, tamano=0.1, duracion=3, db=-8)], dur=1.0)
r("rodadura", [A("rodar")], dur=1.44)
r("arranque", [S("coche_arrancar", intentos=1, frio=0.2, cilindros=4, duracion=2.0, dmax=1.4, fs=0.3)])
r("puerta_coche", [A("puerta_coche", dmax=0.6, fs=0.1)])
r("claxon", [S("claxon", tipo="coche", duracion=0.4)])
r("claxon_camion", [S("claxon", tipo="camion", duracion=0.7)], fx=[rev("ciudad", 0.1)])
r("claxon_bici", [S("bicicleta", accion="timbre")])
r("claxon_helados", [Q("celesta", "E6:0.18 G6:0.18 A6:0.18 G6:0.18 E6:0.18 D6:0.18 E6:0.35")], fx=[rev("exterior", 0.15)])
r("frenazo", [S("frenazo", velocidad=0.7, superficie="asfalto", duracion=0.9)])
r("choque", [A("choque", dmax=1.2, fs=0.3)])
r("choque_leve", [S("abolladura_metal", objeto="coche", fuerza=0.35, tamano=0.4)])
r("intermitente", [S("clic", estilo="metalico", tono=0.6, duracion=0.03, t=0.01), S("clic", estilo="metalico", tono=0.45, duracion=0.03, t=0.41)], dur=0.8)
r("radio_cambio", [S("interferencia", duracion=0.3, intensidad=0.6), S("interruptor", estado="encendido", db=-6)])

# ================================================================== el taller y los imprevistos
r("pinchazo", [A("pinchazo", dmax=1.4, fs=0.3)])
r("reserva", [S("aviso", estilo="suave", tono=0.4, repeticiones=2)])
r("motor_seco", [S("coche_arrancar", intentos=3, frio=1.0, cilindros=4, duracion=3.0)], dur=1.2)
r("repostar", [A("gasolina", dmax=1.8, fs=0.2)])
r("reparar", [S("golpe_metal", forma="barra", tamano=0.4, fuerza=0.7, duracion=0.4),
              S("taladro", material="metal", duracion=1.5, dmax=0.45, fs=0.1, t=0.3, db=-3)])
r("pintura", [A("espray", dmax=1.4, fs=0.3)])
r("alarma", [S("alarma_coche", duracion=3.0, distancia=0.1)], dur=1.0)
r("ganzua", [S("cerradura_llave", accion="abrir", desgaste=0.8, tamano=0.3, db=-4),
             S("clic", estilo="metalico", tono=0.9, duracion=0.02, t=0.55), S("clic", estilo="metalico", tono=0.85, duracion=0.02, t=0.72),
             S("clic", estilo="metalico", tono=0.95, duracion=0.02, t=0.86)], dur=1.0)
r("cristal", [S("rotura_vidrio", objeto="ventana", fuerza=0.8, duracion=0.8)])
r("fuego", [S("hoguera", tamano=0.5, intensidad=0.6, duracion=6)], dur=1.94)

# ================================================================== transporte
r("motor_lancha", [S("barco_motor", tipo="lancha", carga=0.6, duracion=2.0), S("rio", caudal=0.8, duracion=3, db=-8)], dur=1.0)
r("motor_barco", [S("barco_motor", tipo="pesquero", carga=0.4, duracion=2.0, semitonos=-3), S("olas_mar", fuerza=0.4, duracion=6, db=-3)], dur=1.0)
r("sirena_barco", [N("tuba", "A1", 1.6, f=0.8, fs=0.3), N("fagot", "A2", 1.6, f=0.6, db=-6, fs=0.3)], fx=[rev("exterior", 0.35)])
r("motor_helicoptero", [S("helicoptero", palas=4, maniobra=0.2, distancia_m=5, duracion=2.0)], dur=1.0)
r("motor_avioneta", [S("avion_helice", motores=1, sobrevuelo=False, distancia_m=30, duracion=3.0)], dur=1.0)
r("avion", [A("avion")], dur=3.0)
r("avion_despegue", [S("avion_reaccion", empuje=1.0, sobrevuelo=True, distancia_m=100, duracion=4.0)])
r("tren", [A("tren")], dur=2.0)
r("tren_silbato", [N("flauta", "[A5 C#6 E6]", 1.3, f=0.8)], fx=[rev("exterior", 0.3)])
r("tranvia", [A("tranvia")], dur=2.0)
r("tranvia_campana", [Q("campana_fm", "D5:0.25 D5:0.6")], fx=[rev("ciudad", 0.15)])
r("tono_altitud", [N("sinte_fm", "E5", 0.11, f=0.6)])
r("tono_alineacion", [S("tick", estilo="digital", tono=0.7, duracion=0.03), S("tick", estilo="digital", tono=0.7, duracion=0.03, t=0.06)])
r("turbulencia", [S("rafaga_viento", fuerza=0.6, duracion=1.3), S("equipo_tintineo", tipo="hebillas", pasos=4, velocidad=0.8, t=0.2, db=-6)])
r("alarma_cabina", [S("alerta_peligro", urgencia=0.8, tono=0.5, duracion=0.6)])
r("aterrizaje", [S("impacto", material="goma", forma="irregular", tamano=0.9, fuerza=0.7, duracion=0.3),
                 S("frenazo", velocidad=0.3, superficie="asfalto", duracion=0.4, t=0.05, db=-4),
                 S("rodar_objeto", material="plastico", superficie="hormigon", tamano=0.9, velocidad=0.6, duracion=1.0, t=0.3, db=-6)])

# ================================================================== disparos: cada arma, su estampido
r("disparo_pistola", [S("disparo", arma="pistola", entorno="ciudad", distancia_m=3)])
r("disparo_revolver", [S("disparo", arma="revolver", entorno="ciudad", distancia_m=3)])
r("disparo_silenciado", [S("disparo_silenciado", arma="pistola", subsonica=True, entorno="ciudad")])
r("disparo_rafaga", [S("disparo", arma="ametralladora", entorno="ciudad", distancia_m=3, dmax=0.16, fs=0.04)])
r("disparo_subfusil", [S("disparo", arma="subfusil", entorno="pasillo", distancia_m=4, dmax=0.2, fs=0.05)])
r("disparo_escopeta", [S("disparo", arma="escopeta", entorno="exterior", distancia_m=4)])
r("disparo_corredera", [S("disparo", arma="escopeta", entorno="exterior", distancia_m=3), S("escopeta_bombeo", velocidad=0.6, t=0.5)])
r("disparo_rifle", [S("disparo", arma="rifle", entorno="montana", distancia_m=4)])
r("disparo_palanca", [S("disparo", arma="rifle", entorno="bosque", distancia_m=3), S("recarga", tipo="rifle", velocidad=0.8, t=0.5)])
r("disparo_fusil", [S("disparo", arma="fusil_asalto", entorno="exterior", distancia_m=3, dmax=0.3, fs=0.06)])
r("disparo_semiautomatico", [S("disparo", arma="francotirador", entorno="nave", distancia_m=3, dmax=0.42, fs=0.08)])
r("cohete", [S("lanzallamas", duracion=1.0, potencia=0.7, fs=0.3), S("fuegos_artificiales", tipo="silbido", altura=0.3, distancia_m=20, dmax=1.0, fs=0.3, db=-4)])
r("lanzagranadas", [S("lanzagranadas_disparo", entorno="ciudad", distancia_m=3)])
r("lanzar", [S("espada_corte_aire", velocidad=0.4, tamano=0.6, duracion=0.3), S("ropa_movimiento", tela="algodon", duracion=0.2, db=-8)])

# ================================================================== combate
r("tono_objetivo", [N("sinte_fm", "B6", 0.07, f=0.6)])
r("tono_apuntado", [N("sinte_fm", "E5", 0.04, f=0.5)])
r("amartillar", [S("amartillar", arma="pistola")])
r("bala_silbido", [S("bala_zumbido", tipo="supersonica", distancia_m=2, lado=0.0, fx=["recortar:inicio=0.22,duracion=0.4", "fundido:entrada=0.02,salida=0.1"])])
r("bala_impacto", [S("impacto_bala", superficie="hormigon", dmax=0.16, fs=0.04)])
r("recarga", [S("recarga", tipo="pistola")])
r("sin_balas", [S("sin_municion", arma="pistola")])
r("recoger_municion", [S("casquillo_cae", superficie="metal", cantidad=4, dmax=0.6, fs=0.15)])
r("golpe", [S("punetazo", objetivo="cuerpo", fuerza=0.8, dmax=0.18, fs=0.05)])
r("golpe_aire", [S("espada_corte_aire", velocidad=0.8, tamano=0.2, duracion=0.15)])
r("navaja", [S("cuchillo_apunalar", accion="tajo", dmax=0.25, fs=0.05)])
r("hacha", [S("hacha_golpe", objetivo="tronco", silbido=True)])
r("explosion", [S("explosion", tamano=0.7, distancia_m=30, entorno="ciudad", duracion=2.5)])
r("dolor", [S("punetazo", objetivo="cuerpo", fuerza=0.9), S("impacto_subgrave", intensidad=0.5, duracion=1.0, dmax=0.45, fs=0.2, db=-6)])
r("latido", [S("latido_corazon", bpm=60, fuerza=0.7, duracion=4)], dur=1.0)
r("curar", [S("curacion", tono=0.5, brillo=0.6, duracion=1.0)])
r("dolor_npc", [S("quejido_dolor", voz="masculina", intensidad=0.6)])
r("dolor_mujer", [S("quejido_dolor", voz="femenina", intensidad=0.6)])
r("muerte_npc", [S("grito", voz="masculina", tipo="dolor", duracion=0.5), S("caida_cuerpo", peso=0.6, superficie="hormigon", t=0.45)])
r("hospital_despertar", [S("respiracion", estado="calma", via="nariz", duracion=3, dmax=2.6, fe=0.5, fs=0.5, db=-4),
                         N("pad_calido", "[C4 E4 G4]", 2.4, f=0.5, db=-8),
                         S("aviso", estilo="suave", tono=0.75, duracion=0.15, t=0.3, db=-8), S("aviso", estilo="suave", tono=0.75, duracion=0.15, t=1.3, db=-8)],
  fx=[rev("habitacion", 0.2)])

# ================================================================== la policía
r("estrella_sube", [Q("metales", "D4:0.1 G#4:0.35")])
r("estrella_baja", [Q("marimba", "A5:0.12 F5:0.12 D5:0.4")])
r("buscando", [S("timbal", nota="D2", duracion=0.3, apagado=0.8)])
r("policia_perdida", [Q("trompa", "C4:0.15 E4:0.15 G4:0.15 C5:0.6")], fx=[rev("sala", 0.2)])
r("sirena", [S("sirena", tipo="policia", doppler=False, duracion=4)], dur=2.0)
r("sirena_ambulancia", [S("sirena", tipo="ambulancia", doppler=False, duracion=4)], dur=1.6)
r("helicoptero_policia", [S("helicoptero", palas=5, maniobra=0.6, distancia_m=80, duracion=4)], dur=2.0)
r("megafono", [S("interruptor", estado="encendido", db=-4), S("interferencia", duracion=0.4, intensidad=0.4, t=0.08),
               N("sinte_fm", "B6", 0.6, t=0.3, f=0.5, db=-8)], fx=["megafono:saturacion=6"])
r("esposas", [A("esposas", dmax=0.9, fs=0.15)])
r("celda", [A("celda", dmax=1.6, fs=0.3)])
r("multa", [S("silbido_humano", tipo="llamada")])
r("emisora", [S("interferencia", duracion=0.3, intensidad=0.5), S("aviso", estilo="digital", tono=0.7, repeticiones=2, t=0.25)],
  fx=["radio:ruido=0.08,saturacion=4"])

# ================================================================== la gente
r("paso_npc", [S("paso", superficie="hormigon", calzado="zapatilla", peso=0.3)])
r("murmullo", [S("multitud_murmullo", personas=3, animacion=0.4, lugar="exterior", duracion=4, dmax=0.6, fe=0.05, fs=0.15)])
r("grito", [S("grito", voz="masculina", tipo="rabia", duracion=0.7)])
r("grito_hombre", [S("grito", voz="masculina", tipo="miedo", duracion=0.7)])
r("grito_mujer", [S("grito", voz="femenina", tipo="miedo", duracion=0.7)])
r("panico", [A("panico", dmax=2.4, fs=0.4)])
r("evento", [Q("pizzicato", "D4:0.12 A4:0.12 D5:0.4")])
r("ladrido", [S("perro_ladrido", tamano=0.5, agresividad=0.4, ladridos=2)])
r("perro_olfatea", [A("olfatear", dmax=0.8, fs=0.15)])

# ================================================================== en casa
r("comer", [A("morder", dmax=1.0, fs=0.2), S("tragar", nervios=0.2, t=0.9, db=-4)])
r("beber", [S("beber_trago", tragos=2, ansia=0.3)])
r("nevera", [A("nevera", fx=["recortar:inicio=0.45,duracion=1.4", "fundido:entrada=0.01,salida=0.3"])])
r("cocina_cortar", [A("cortar", dmax=1.8, fs=0.3)])
r("cocina_freir", [A("freir", dmax=2.6, fe=0.1, fs=0.5)])
r("cocina_hervir", [S("hervir", intensidad=0.7, tapa=True, duracion=3, dmax=2.4, fs=0.4)])
r("plato_servido", [A("plato", dmax=1.0, fs=0.2)])
r("timbre", [S("timbre_puerta", tipo="din_don")])

# ================================================================== el dinero
r("dinero", [S("moneda", estilo="realista", monedas=4)])
r("caja", [S("caja_registradora", cajon=True)])
r("cesta", [S("cadena_metal", accion="caer", grosor=0.2, duracion=0.5, intensidad=0.4, dmax=0.45, fs=0.1)])
r("bolsa", [S("ropa_movimiento", tela="nylon", intensidad=0.6, duracion=0.4, movimientos=2), N("kalimba", "E5", 0.25, t=0.3, f=0.5, db=-4)])
r("recoger", [S("recoger_objeto", material="generico", musical=0.3)])

# ================================================================== avisos e interfaz: madera, pocas notas
r("menu_mover", [S("desplazar", estilo="madera", tono=0.6, duracion=0.03)])
r("menu_ok", [S("confirmar", estilo="madera", intervalo="quinta")])
r("menu_atras", [S("cancelar", estilo="madera")])
r("menu_borde", [S("desactivado", estilo="madera", duracion=0.08)])
r("menu_ajuste", [S("clic", estilo="madera", tono=0.3, brillo=0.3, duracion=0.03)])
r("error", [S("error", estilo="madera", gravedad=0.6)])
r("notificacion", [S("notificacion", estilo="cristal", acorde="sexta")])
r("movil", [S("telefono_suena", tipo="vibracion", duracion=2.0, dmax=0.6, fs=0.1), S("foco", estilo="cristal", tono=0.8, duracion=0.05, t=0.05, db=-6)])
r("dialogo", [S("clic_suave", estilo="madera", duracion=0.05)])
r("guardado", [S("libro_cerrar", tapas="duras", fuerza=0.5, tamano=0.5)])
r("logro", [S("logro", estilo="cristal", duracion=1.2)])
r("nivel", [S("subir_nivel", timbre="campanas")])
r("reloj", [S("tick", estilo="metalico", tono=0.5, duracion=0.03)])
r("pasan_horas", [S("reloj_tic_tac", tipo="mesa", duracion=4, fx=["velocidad:factor=2.5"]), N("pad_calido", "[C4 G4]", 1.6, f=0.4, db=-10)])
r("gallo", [S("gallo")])
r("buho", [S("buho", distancia=0.3)], fx=[rev("bosque", 0.2)])
r("campanadas", [S("campanas_iglesia", modo="horas", campanas=1, distancia=0.3, duracion=5)])

# ================================================================== el trabajo: lo bueno sube, lo malo baja
r("mision_ok", [S("victoria_corta", timbre="metales")])
r("mision_fallo", [S("derrota", timbre="cuerdas")])
r("jornada", [S("timbre_puerta", tipo="zumbador"), S("palanca", tamano=0.3, fuerza=0.6, t=1.1)])
r("ascenso", [Q("metales", "D5:0.12 F#5:0.12 A5:0.12 D6:0.6")], fx=[rev("sala", 0.2)])
r("despido", [S("portazo", material="madera", espacio="pasillo", fuerza=0.7), Q("piano", "A4:0.25 F4:0.25 D4:0.6", t=0.3)], fx=[rev("habitacion", 0.15)])
r("diploma", [S("pasar_pagina", velocidad=0.4), N("cuerdas", "[D4 F#4 A4 D5]", 1.1, t=0.2, f=0.6)], fx=[rev("sala", 0.25)])
r("titulo", [Q("trompeta", "C5:0.1 C5:0.1 G5:0.4"), N("cuerdas", "[C4 E4 G4 C5]", 1.0, t=0.5, f=0.6)], fx=[rev("sala", 0.25)])
r("inspeccion", [S("llamar_puerta", golpes=3, puerta="madera", fuerza=0.6), S("pasar_pagina", t=0.6),
                 S("golpe_madera", golpeador="mazo", tamano=0.3, fuerza=0.7, t=0.95)])
r("factura", [S("impresora", tipo="inyeccion", duracion=2.0, dmax=0.7, fs=0.1), N("tuba", "C2", 0.35, t=0.7, f=0.6)])
r("donativo", [S("moneda", estilo="realista", monedas=6), N("campana_fm", "G5", 0.6, t=0.4, f=0.5, db=-10)], fx=[rev("habitacion", 0.15)])
r("prestigio", [Q("celesta", "G5:0.1 B5:0.1 D6:0.5")], fx=[rev("sala", 0.2)])
r("fama", [Q("guitarra_electrica", "E3:0.1 G3:0.1 B3:0.35"), S("chasquido_dedos", chasquidos=1, t=0.2, db=-4)])
r("animo_sube", [Q("kalimba", "C5:0.1 G5:0.3")])
r("animo_baja", [Q("kalimba", "G4:0.12 C4:0.35")])

# ================================================================== los barrios
r("territorio", [S("taiko", tamano=0.8, fuerza=0.9), Q("trompa", "C4:0.25 G4:0.25 C5:0.9", t=0.15)], fx=[rev("exterior", 0.25)])
r("amenaza_barrio", [S("taiko", tamano=0.7, fuerza=f, t=t) for t, f in ((0.0, 0.6), (0.35, 0.7), (0.6, 0.8), (0.78, 0.9), (0.9, 1.0))]
  + [Q("cuerdas", "C#4:0.3 D4:0.4", t=0.5, db=-3)], fx=[rev("exterior", 0.2)])
r("barrio_defendido", [S("caja_marcha", fuerza=0.5, t=t) for t in (0.0, 0.06, 0.12, 0.18, 0.24, 0.3)]
  + [Q("metales", "G4:0.12 B4:0.12 D5:0.6", t=0.36)], fx=[rev("exterior", 0.2)])
r("barrio_perdido", [S("gong", tipo="tamtam", duracion=2.0, fuerza=0.6), Q("chelo", "D4:0.3 B3:0.3 G3:0.8", t=0.2)], fx=[rev("exterior", 0.3)])

# ================================================================== jugar en línea: parejas que se reflejan
r("amigo_entra", [Q("vibrafono", "C5:0.12 E5:0.12 G5:0.4")], fx=[rev("habitacion", 0.15)])
r("amigo_sale", [Q("vibrafono", "G5:0.12 E5:0.12 C5:0.4")], fx=[rev("habitacion", 0.15)])
r("chat", [S("mensaje", enviado=False)])
r("chat_personaje", [Q("piano_electrico", "D4:0.2 A4:0.4")], fx=[rev("habitacion", 0.15)])
r("chat_fuera", [S("claves", fuerza=0.6), S("claves", fuerza=0.5, afinacion=-3, t=0.12)])
r("chat_accion", [S("ropa_movimiento", tela="algodon", duracion=0.2), N("kalimba", "A4", 0.25, t=0.18, f=0.6)])
r("espera_servidor", [N("pad_calido", "E4", 0.7, f=0.4), N("pad_calido", "B3", 0.8, t=0.8, f=0.35)], fx=[rev("sala", 0.2)])

# ================================================================== minijuegos
r("pesca_lanzar", [A("lanzar_cana", dmax=0.9, fs=0.2), S("salpicadura", tamano=0.15, t=0.85)])
r("pez_pica", [S("salpicadura", tamano=0.25), S("burbujas", cantidad=0.3, tamano=0.4, duracion=2.0, dmax=0.5, fs=0.2, t=0.1)])
r("carrete", [A("carrete", dmax=1.0, fs=0.2)])
r("diana", [S("muelle_resorte", tamano=0.3, tension=0.6, duracion=0.4)])
r("diana_ok", [S("flecha_impacto", diana="madera", dmax=0.3, fs=0.1), N("glockenspiel", "E7", 0.2, f=0.5, db=-8)])
r("ruleta", [A("ruleta", dmax=2.6, fs=0.4)])
r("dados", [A("dados", dmax=1.0, fs=0.2)])
r("campana_ring", [S("campanazo_metal", tamano=0.3, golpeador="martillo", duracion=1.0, fuerza=0.7, rep=3, cada=0.18)])
r("simon_0", [N("vibrafono", "G5", 0.4, f=0.7)])
r("simon_1", [N("vibrafono", "E5", 0.4, f=0.7)])
r("simon_2", [N("vibrafono", "C5", 0.4, f=0.7)])
r("simon_3", [N("vibrafono", "G4", 0.4, f=0.7)])

# ================================================================== ambientes: camas largas, en bucle y en estéreo
r("amb_ciudad", [A("amb_ciudad")], dur=7.7, mono=False)
r("amb_residencial", [A("amb_residencial")], dur=7.7, mono=False)
r("amb_industrial", [A("amb_industrial")], dur=5.7, mono=False)
r("amb_parque", [A("amb_parque")], dur=9.7, mono=False)
r("amb_playa", [A("amb_playa")], dur=8.7, mono=False)
r("amb_puerto", [A("amb_puerto")], dur=8.7, mono=False)
r("amb_mar", [A("amb_mar")], dur=9.7, mono=False)
r("amb_campo", [A("amb_campo")], dur=9.7, mono=False)
r("amb_montana", [A("amb_montana")], dur=9.7, mono=False)
r("amb_noche", [A("amb_noche")], dur=5.8, mono=False)
r("lluvia", [A("lluvia")], dur=4.7, mono=False)
r("trueno", [A("trueno", fs=0.8)], mono=False)
r("viento_playa", [A("viento_playa", dmax=8.7, fe=0.5, fs=1.0)], mono=False)
r("multitud", [A("gentio")], dur=5.7)
r("gaviota", [S("gaviota", distancia=0.2)], fx=[rev("exterior", 0.2)])
r("pajaro", [S("pajaro", especie="gorrion")])
r("martillo", [S("golpe_madera", golpeador="metal", tamano=0.4, fuerza=0.8, rep=3, cada=0.4)], fx=[lejos(120, "ciudad")])
r("claxon_lejano", [S("claxon", tipo="coche", duracion=0.35)], fx=[lejos(200, "ciudad")])
r("sirena_lejana", [S("sirena", tipo="bomberos", duracion=3.0)], fx=[lejos(400, "ciudad")])

# ================================================================== la vida social
r("afinidad_sube", [Q("arpa", "E5:0.1 G#5:0.1 B5:0.1 E6:0.6")], fx=[rev("sala", 0.2)])
r("afinidad_baja", [Q("arpa", "E5:0.15 C5:0.15 A4:0.9")], fx=[rev("sala", 0.2)])
r("cita", [Q("celesta", "C5:0.12 E5:0.12 A5:0.12 C6:0.8"), N("pad_calido", "[A3 C4 E4]", 1.1, f=0.4, db=-8)], fx=[rev("sala", 0.25)])
r("regalo", [A("regalo", dmax=0.8, fs=0.15)])
r("pareja", [S("latido_corazon", bpm=100, fuerza=0.6, duracion=2, dmax=0.8, fs=0.2), Q("arpa", "C5:0.1 E5:0.1 G5:0.1 C6:0.6", t=0.7)], fx=[rev("sala", 0.2)])
r("noche_juntos", [N("pad_calido", "[F3 A3 C4 E4]", 2.9, f=0.5, fs=1.2)], fx=[rev("salon", 0.3)])
r("ruptura", [S("rotura_ceramica", objeto="taza", fuerza=0.5, db=-4), Q("chelo", "D4:0.4 C4:0.4 A3:1.5", t=0.3)], fx=[rev("salon", 0.25)])

# ================================================================== las sustancias
r("tomar_copa", [A("copa", dmax=1.2, fs=0.2), S("golpe_vidrio", objeto="copa", fuerza=0.4, t=1.1, db=-4)])
r("tomar_hierba", [A("fumar", dmax=2.2, fs=0.4)])
r("tomar_pastillas", [A("pastillas", dmax=0.6, fs=0.1), S("tragar", nervios=0.3, t=0.6)])
r("tomar_polvo", [S("golpe_carton", tamano=0.1, fuerza=0.2, contenido="vacia", db=-6), S("sorber_nariz", veces=1, mocos=0.0, t=0.35)])
r("tomar_cristal", [S("mechero", tipo="zippo", duracion=1.0), S("burbujas", cantidad=0.6, tamano=0.2, duracion=2.0, dmax=0.9, fs=0.3, t=0.6, db=-4)])
r("bajon", [S("disipar", duracion=1.2, tono=0.3), N("pad_calido", "[C3 D#3 G3]", 1.4, f=0.4, db=-6)], fx=[lp(2500), rev("salon", 0.25)])
r("abstinencia", [S("latido_tension", pulsaciones=110, duracion=2.0, dmax=1.2, fs=0.2), S("zumbido_inestable", duracion=1.2, fallos=0.6, db=-10)])
r("sobredosis", [S("latido_corazon", bpm=40, fuerza=0.8, duracion=3, dmax=1.6, fs=0.3),
                 S("aviso", estilo="suave", tono=0.7, duracion=0.15, t=0.2, db=-6), S("aviso", estilo="suave", tono=0.7, duracion=0.15, t=1.2, db=-6),
                 N("ocarina", "B5", 1.4, t=1.8, f=0.6, db=-6)])
r("trato", [S("pasar_pagina"), S("ropa_movimiento", tela="cuero", duracion=0.4, t=0.35)])
r("rechazo", [S("error", estilo="suave", gravedad=0.3)])
r("paisano", [N("trombon", "[C3 F#3]", 0.9, f=0.6), S("taiko", tamano=0.6, fuerza=0.6)], fx=[rev("sala", 0.2)])
r("precio_ganga", [Q("marimba", "C5:0.08 E5:0.08 G5:0.25")])
r("precio_escasez", [Q("marimba", "G4:0.08 D#4:0.08 C4:0.25")])


# ------------------------------------------------------------------ comprobación contra el catálogo del programa
def _catalogo():
    salida = subprocess.run([EXE, "listar", "todo", "--detalle", "--json"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return {e["nombre"]: e for e in json.loads(salida)}


def _valor(p, v, donde):
    if p["tipo"] == "opcion":
        assert v in p["opciones"], f"{donde}: {p['nombre']}={v!r} no es una de {p['opciones']}"
    elif p["tipo"] in ("real", "entero"):
        v = float(v)
        assert p.get("minimo") is None or v >= p["minimo"], f"{donde}: {p['nombre']}={v} por debajo de {p['minimo']}"
        assert p.get("maximo") is None or v <= p["maximo"], f"{donde}: {p['nombre']}={v} por encima de {p['maximo']}"


def _params(cat, nombre, params, donde):
    assert nombre in cat, f"{donde}: «{nombre}» no está en el catálogo"
    definidos = {p["nombre"]: p for p in cat[nombre].get("parametros", [])}
    for k, v in params.items():
        assert k in definidos, f"{donde}: «{nombre}» no tiene el parámetro «{k}» ({', '.join(definidos)})"
        _valor(definidos[k], v, f"{donde} ({nombre})")


def _efecto(cat, texto, donde):
    nombre, _, resto = texto.partition(":")
    params = dict(x.split("=", 1) for x in resto.split(",")) if resto else {}
    _params(cat, nombre, {k: (v if not v.replace(".", "", 1).isdigit() else float(v)) for k, v in params.items()}, donde)


def comprobar(cat):
    from juego import sintesis
    nombres = set(sintesis.generar())
    falta, sobra = sorted(nombres - set(RECETAS)), sorted(set(RECETAS) - nombres)
    if falta or sobra:
        raise SystemExit(f"Recetas que faltan: {falta}. Que sobran: {sobra}")
    for n, spec in RECETAS.items():
        for e in spec.get("efectos", []):
            _efecto(cat, e, n)
        for capa in spec["capas"]:
            for e in capa.get("efectos", []):
                _efecto(cat, e, n)
            if capa["tipo"] in ("sonido", "patron"):
                _params(cat, capa["nombre"], capa["params"], n)
            elif capa["tipo"] in ("nota", "secuencia"):
                _params(cat, capa["instrumento"], capa["params"], n)
    usadas = {c["ruta"][4:-4] for s in RECETAS.values() for c in s["capas"] if c["tipo"] == "archivo"}
    assert usadas == set(IA), f"Piezas de IA sin usar: {sorted(set(IA) - usadas)}"


# ------------------------------------------------------------------ las órdenes
def _ejecutar(lote, carpeta):
    ruta = os.path.join(carpeta, f"_lote_{os.getpid()}.json")
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lote, f, ensure_ascii=False, indent=1)
    r_ = subprocess.run([EXE, "renderizar", ruta, "--carpeta", carpeta, "--json", "--silencioso"], capture_output=True, text=True, encoding="utf-8")
    if r_.returncode != 0:
        raise SystemExit(r_.stdout[-3000:] + r_.stderr[-3000:])
    return json.loads(r_.stdout)


def generar_ia(carpeta, todas=False):
    """Las piezas de IA, una a una para que un fallo no pierda las demás. Las que ya existen no se repiten."""
    os.makedirs(os.path.join(carpeta, "ia"), exist_ok=True)
    pendientes = [k for k in IA if todas or not os.path.isfile(os.path.join(carpeta, "ia", k + ".wav"))]
    for i, k in enumerate(pendientes, 1):
        d = IA[k]
        capa = {"tipo": "ia", "motor": "stable_audio", "descripcion": d["descripcion"], "duracion": d["duracion"],
                "negativo": d["negativo"], "semilla": d["semilla"]}
        spec = {"salida": f"ia/{k}.wav", "sr": 48000, "capas": [capa], "normalizar": -1.0, "recortar": d["corto"]}
        if d["corto"]:
            spec["efectos"] = ["quitar_silencio:umbral=-50"]
        _ejecutar([spec], carpeta)
        print(f"{i}/{len(pendientes)} {k}", flush=True)
    print(f"{len(pendientes)} piezas de IA hechas en {os.path.join(carpeta, 'ia')}")


def recetas(carpeta):
    comprobar(_catalogo())
    os.makedirs(carpeta, exist_ok=True)
    ia_dir = os.path.abspath(os.path.join(carpeta, "ia")).replace("\\", "/")
    lote = json.loads(json.dumps([RECETAS[n] for n in sorted(RECETAS)]).replace('"@ia/', '"' + ia_dir + "/"))
    with open(os.path.join(carpeta, "lote.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(lote, f, ensure_ascii=False, indent=1)
    print(f"{len(lote)} recetas comprobadas en {os.path.join(carpeta, 'lote.json')} ({len(IA)} piezas de IA)")
    return lote


def renderizar(carpeta, solo=None):
    lote = recetas(carpeta)
    if solo:
        lote = [s for s in lote if s["titulo"] in solo]
    faltan = [k for k in IA if not os.path.isfile(os.path.join(carpeta, "ia", k + ".wav"))]
    if faltan:
        raise SystemExit(f"Faltan piezas de IA ({len(faltan)}): ejecuta antes la orden ia. {faltan[:5]}")
    os.makedirs(os.path.join(carpeta, "wav"), exist_ok=True)
    res = _ejecutar(lote, carpeta)
    print(f"{len(res['archivos'])} sonidos en {res['segundos']:.0f} s")


def montar(carpeta, destino):
    """Los WAV pasan a FLAC con el nombre de cada sonido del juego, más pack.json y CREDITOS.txt."""
    from juego import sintesis
    wav = os.path.join(carpeta, "wav")
    os.makedirs(destino, exist_ok=True)
    con_ia = sorted(n for n, s in RECETAS.items() if any(c["tipo"] == "archivo" for c in s["capas"]))
    for n in sorted(RECETAS):
        d = sintesis.leer_audio(os.path.join(wav, n + ".wav"), mono=False)
        sintesis.escribir_audio(os.path.join(destino, n), d)
    with open(os.path.join(destino, "pack.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"nombre": NOMBRE_PACK,
                   "descripcion": "Todos los sonidos del juego hechos con GeneradorSonidos: síntesis física para la interfaz, las señales, "
                                  "los motores y la música, y Stable Audio Open para los ambientes y lo más realista. Nada grabado.",
                   "licencia": "Sonidos generados para Puerto Bravo con GeneradorSonidos; las piezas de Stable Audio Open, bajo la Stability AI Community License",
                   "grabaciones": 0, "originales_del_juego": 0, "sintesis": len(RECETAS) - len(con_ia), "con_ia": len(con_ia),
                   "autor": "Generado para Puerto Bravo con GeneradorSonidos", "igualar": True}, f, ensure_ascii=False, indent=2)
    lineas = [f"PACK DE SONIDOS «{NOMBRE_PACK.upper()}» PARA PUERTO BRAVO", "",
              f"Los {len(RECETAS)} sonidos del juego, todos hechos con GeneradorSonidos. No hay grabaciones ni sonidos del juego:",
              "cada uno sale de una receta (herramientas\\pack_generador.py).", "",
              f"- {len(RECETAS) - len(con_ia)} con los generadores por síntesis del programa: interfaz, señales de orientación,",
              "  motores, armas, música de los avisos y casi todos los objetos.",
              f"- {len(con_ia)} con Stable Audio Open (inteligencia artificial) dentro del programa: ambientes, lugares y objetos",
              "  realistas que la síntesis no tiene. Licencia Stability AI Community: uso libre por debajo de un millón de",
              "  dólares de ingresos al año.", "",
              "LA LÓGICA", "  Lo que orienta son láminas cortas y estables. Lo bueno sube y lo malo baja. Lo que va en pareja",
              "  (entrar y salir, sube y baja) es la imagen de su contrario. Los menús son de madera.", "",
              "INSTALAR PARA PROBARLO", "  Copia esta carpeta entera dentro de data\\sonidos del juego y elígela en",
              "  Opciones, Sonido y música, Pack de sonidos.", "",
              "LOS QUE LLEVAN IA", "  " + ", ".join(con_ia)]
    with open(os.path.join(destino, "CREDITOS.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"{len(RECETAS)} sonidos en {destino} ({len(con_ia)} con IA)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "ia":
        generar_ia(a[1], todas="--todas" in a)
    elif len(a) >= 2 and a[0] == "recetas":
        recetas(a[1])
    elif len(a) >= 2 and a[0] == "renderizar":
        renderizar(a[1], solo=set(a[2:]) or None)
    elif len(a) >= 3 and a[0] == "montar":
        montar(a[1], a[2])
    else:
        print(__doc__)
