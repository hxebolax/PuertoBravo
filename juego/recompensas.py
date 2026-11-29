"""Cazarrecompensas (1.8.0, issue 56): un trabajo con el tablón de recompensas de la comisaría.

En cualquier comisaría hay un tablón con la gente que busca la policía: cada uno con su nombre y su mote, el delito, una
descripción para reconocerle, el barrio en el que se le vio y lo que pagan por él, vivo o como sea. Eliges uno y el GPS
te lleva a ese barrio. Allí tienes que encontrarle: cuando estás cerca aparece, y el juego dice que alguien encaja con
la descripción. Unos echan a correr, otros se defienden, y los peligrosos van acompañados.

Vivo se cobra más: dale el alto con la H o redúcele sin matarle hasta que se rinda, y con Intro le esposas. Si cae, se
cobra lo de «como sea», que es menos, los vecinos lo ven peor y, si no te había atacado él, es un delito como cualquier
otro. Si se te escapa o se pasa el plazo, se pierde el encargo.

La gente buscada está en los datos (vida.json, sección buscados) y los números y las frases en la sección
cazarrecompensas, que un mod puede cambiar. Cada día el tablón de cada localidad trae otros, y quien ya has entregado no
vuelve a salir en unos días. No depende de la policía del servidor: también vale conectado.
"""
from .i18n import tr
import math
import random

from . import gente as G
from .ajustes import Ajustes
from .entidades import Persona

AJ = Ajustes("cazarrecompensas", {
    "por_dia": 3, "plazo_dias": 2, "vuelve_dias": 5, "radio_aparece": 70, "radio_reacciona": 28, "escapa_metros": 200,
    "huye_prob": 55, "escoltas_por_peligro": 1, "variacion": 20, "alto_prob": 40, "alto_arma": 25,
    "ciudadania_vivo": 2, "ciudadania_muerto": 3, "reputacion_muerto": 2,
}, {
    "frases_acepta": [tr("Arrancas el papel de {alias} del tablón. El GPS te lleva a {barrio}, donde le vieron por última vez. Tienes hasta pasado mañana."),
                      tr("El agente de guardia te da una copia de la ficha de {alias}: «Se le vio por {barrio}. Vivo vale más». El GPS te lleva allí.")],
    "frases_zona": [tr("Estás en {barrio}, donde se vio a {alias}. Busca a alguien así: {desc}"), tr("Esto es {barrio}: por aquí anda {alias}. {desc}")],
    "frases_visto": [tr("¡Ahí está! Alguien que encaja con la descripción de {alias}: {situar}. Pulsa Q para fijarlo."),
                     tr("Lo tienes: {alias}, {situar}. Está tal como dice la ficha. Q para fijarlo.")],
    "frases_huye": [tr("{alias} te ha visto venir y echa a correr."), tr("{alias} sale corriendo en cuanto te ve. ¡Que no se escape!")],
    "frases_pelea": [tr("{alias} no piensa dejarse coger: saca el arma."), tr("{alias} se da la vuelta, te mira y se lleva la mano a la cintura.")],
    "frases_rinde": [tr("{alias} levanta las manos: ¡Vale, vale, me entrego! Acércate y pulsa Intro para esposarle."),
                     tr("{alias} se deja caer de rodillas con las manos en la nuca. Acércate y pulsa Intro para esposarle.")],
    "frases_no_obedece": [tr("{alias} no te hace ni caso."), tr("{alias} se ríe y sigue a lo suyo.")],
    "frases_esposas": [tr("Le pones las esposas a {alias}. Llamas a la comisaría y al rato llega una patrulla a por él. Cobras {euros} euros."),
                       tr("Esposas puestas. Una patrulla se lleva a {alias} y te transfieren la recompensa entera: {euros} euros.")],
    "frases_muerto": [tr("{alias} no se levanta. La comisaría confirma que era quien buscaban: cobras {euros} euros, menos que vivo."),
                      tr("Se acabó {alias}. Te pagan lo de como sea, {euros} euros, y en el barrio se comenta cómo ha sido.")],
    "frases_escapa": [tr("{alias} se te ha escapado. Habrá que esperar a que vuelva a salir en el tablón."), tr("Le has perdido la pista a {alias}: el encargo se acaba.")],
    "frases_caduca": [tr("El encargo de {alias} ha caducado: otro cazarrecompensas se te ha adelantado."), tr("Se acaba el plazo de {alias}. La recompensa ya no es para ti.")],
    "frases_dejar": [tr("Devuelves la ficha de {alias} al tablón."), tr("Dejas el encargo de {alias}. Otro se encargará.")],
    "frases_buscado": [tr("El agente de guardia te mira la cara y luego mira un cartel: «Con lo que tienes encima, ¿vienes a cobrar recompensas?». Primero que dejen de buscarte."),
                       tr("Con la policía buscándote, aquí no te dan trabajo. Vuelve cuando te hayan perdido.")],
})
PELIGRO = {1: tr("poco peligroso"), 2: tr("peligroso"), 3: tr("muy peligroso: va armado y acompañado")}
BUSCADOS = [
    {"id": "el_tuerto", "nombre": tr("Rufino Calvo"), "alias": tr("el Tuerto"), "genero": "h", "delito": tr("atracos a gasolineras"), "peligro": 2, "arma": "pistola", "salud": 80, "vivo": 1800, "muerto": 900,
     "desc": tr("Un hombre de unos cincuenta años, calvo, con un parche en el ojo izquierdo y una cazadora de cuero gastada.")},
    {"id": "la_gata", "nombre": tr("Celia Montes"), "alias": tr("la Gata"), "genero": "m", "delito": tr("robos en casas de lujo"), "peligro": 1, "arma": "navaja", "salud": 60, "vivo": 1200, "muerto": 500,
     "desc": tr("Una mujer delgada de treinta y pocos, pelo negro recogido y ropa oscura y ajustada. Se mueve sin hacer ruido.")},
]


def buscados(datos):
    """La gente buscada de los datos, o la de serie si no hay."""
    lista = [b for b in datos.get("buscados", []) if isinstance(b, dict) and b.get("id") and b.get("alias")]
    return lista or BUSCADOS


def _redondo(n):
    return int(round(n / 10.0)) * 10


class Recompensas:
    """Mixin de Partida."""

    def caza_iniciar(self):
        self.caza_obj = None             # la persona que buscas, cuando ya ha aparecido en la calle
        self.caza_escolta = []
        self.caza_en_zona = False

    # ------------------------------------------------------------------ el tablón
    def caza_tablon(self, mapa=None):
        """Los buscados de hoy en el tablón de esta localidad: cada día otros, y siempre los mismos para el mismo día."""
        m = self.mapas.get(mapa) if mapa else self.mundo
        j = self.j
        hechos = dict(getattr(j, "caza_hechos", None) or {})
        lista = [b for b in buscados(self.datos) if (not b.get("mapas") or m.id in b.get("mapas")) and self.dia - int(hechos.get(b["id"], -999)) >= AJ("vuelve_dias")]
        rng = random.Random(f"{j.semilla}:{self.dia}:{m.id}:tablon")
        rng.shuffle(lista)
        barrios = [b for b in m.barrios if b.get("i") and b.get("j")]
        out = []
        for b in lista[:max(0, AJ.entero("por_dia"))]:
            barrio = rng.choice(barrios) if barrios else None
            var = AJ("variacion") / 100.0
            f = 1.0 + rng.uniform(-var, var)
            out.append(dict(b, mapa=m.id, barrio=barrio["id"] if barrio else "", barrio_nombre=barrio.get("nombre", "") if barrio else m.nombre,
                            vivo=_redondo(float(b.get("vivo", 1000)) * f), muerto=_redondo(float(b.get("muerto", 500)) * f),
                            peligro=max(1, min(3, int(b.get("peligro", 1) or 1)))))
        return out

    def caza_ficha_txt(self, b):
        return tr('{alias}, {nombre}: {delito}. Se le vio por {barrio}. Vivo, {vivo} euros; como sea, {muerto}').format(
            alias=b["alias"], nombre=b.get("nombre", ""), delito=b.get("delito", ""), barrio=b["barrio_nombre"], vivo=b["vivo"], muerto=b["muerto"])

    def caza_aceptar(self, b):
        j = self.j
        if j.estrellas:
            self.app.son("error")
            self.decir(AJ.frase("frases_buscado"), True)
            return False
        if getattr(j, "caza", None):
            self.app.son("error")
            self.decir(tr('Ya vas detrás de {alias}. Termina con eso, o deja el encargo en el tablón.').format(alias=j.caza["alias"]), True)
            return False
        m = self.mapas.get(b["mapa"]) or self.mundo
        barrio = next((x for x in m.barrios if x["id"] == b["barrio"]), None) or m.barrios[0]
        rng = random.Random(f"{j.semilla}:{self.dia}:{b['id']}:escondite")
        x, y = self._caza_escondite(m, barrio, rng)
        cx, cy = self._caza_centro(m, barrio)
        j.caza = {"id": b["id"], "alias": b["alias"], "nombre": b.get("nombre", ""), "desc": b.get("desc", ""), "delito": b.get("delito", ""), "genero": b.get("genero", "h"),
                  "peligro": b["peligro"], "clase": b.get("clase") or "", "arma": b.get("arma") or "", "salud": float(b.get("salud", 70) or 70),
                  "vivo": int(b["vivo"]), "muerto": int(b["muerto"]), "mapa": m.id, "barrio": barrio["id"], "barrio_nombre": barrio.get("nombre", m.nombre),
                  "x": x, "y": y, "cx": cx, "cy": cy, "dia_fin": self.dia + AJ.entero("plazo_dias")}
        self.caza_obj = None
        self.caza_en_zona = False
        self.son("notificacion", cat="interfaz")
        self.decir(AJ.frase("frases_acepta", alias=b["alias"], barrio=j.caza["barrio_nombre"]), True)
        if m is self.mundo:
            self.fijar_gps(cx, cy, tr('{barrio}, donde se vio a {alias}').format(barrio=j.caza["barrio_nombre"], alias=b["alias"]), callar=True)
        return True

    def _caza_centro(self, m, barrio):
        from . import mundo as M
        i0, i1 = barrio["i"]
        j0, j1 = barrio["j"]
        return m.punto_libre((i0 + i1 + 1) / 2.0 * M.B, (j0 + j1 + 1) / 2.0 * M.B)

    def _caza_escondite(self, m, barrio, rng):
        """Un punto de la acera de alguna calle del barrio: ahí espera hasta que llegas."""
        from . import mundo as M
        i0, i1 = barrio["i"]
        j0, j1 = barrio["j"]
        for _ in range(12):
            bi, bj = rng.randint(i0, i1), rng.randint(j0, j1)
            if rng.random() < 0.5:
                x, y = bi * M.B + rng.choice((-1, 1)) * (M.CALZADA + 1.5), bj * M.B + rng.uniform(15, M.B - 15)
            else:
                x, y = bi * M.B + rng.uniform(15, M.B - 15), bj * M.B + rng.choice((-1, 1)) * (M.CALZADA + 1.5)
            if m.transitable(x, y):
                return float(x), float(y)
        return m.punto_libre(*self._caza_centro(m, barrio))

    def caza_dejar(self):
        j = self.j
        c = getattr(j, "caza", None)
        if not c:
            return
        self._caza_quitar()
        j.caza = None
        self.decir(AJ.frase("frases_dejar", alias=c["alias"]), True)

    def _caza_quitar(self):
        for p in [self.caza_obj] + list(self.caza_escolta):
            if p is not None and p in self.personas and not p.muerto:
                self.personas.remove(p)
        if self.objetivo in [self.caza_obj] + list(self.caza_escolta):
            self.objetivo = None
        self.caza_obj = None
        self.caza_escolta = []

    def caza_txt(self):
        c = getattr(self.j, "caza", None)
        if not c:
            return tr("No vas detrás de nadie.")
        m = self.mapas.get(c["mapa"])
        donde = c["barrio_nombre"] + ("" if m is self.mundo or m is None else tr(', en {localidad}').format(localidad=m.nombre))
        return tr('Buscas a {alias}, {nombre}, por {delito}. Se le vio por {donde}. {desc} Vivo, {vivo} euros; como sea, {muerto}. Tienes hasta el día {dia}.').format(
            alias=c["alias"], nombre=c["nombre"], delito=c["delito"], donde=donde, desc=c["desc"], vivo=c["vivo"], muerto=c["muerto"], dia=c["dia_fin"])

    # ------------------------------------------------------------------ en la calle
    def actualizar_caza(self, dt):
        j = self.j
        c = getattr(j, "caza", None)
        if not c:
            return
        if self.dia > c["dia_fin"] and (self.caza_obj is None or self.caza_obj.muerto):
            self._caza_quitar()
            j.caza = None
            self.decir(AJ.frase("frases_caduca", alias=c["alias"]))
            return
        if c["mapa"] != self.mundo.id:
            self.caza_obj = None
            self.caza_escolta = []
            self.caza_en_zona = False
            return
        x, y = self.pos()
        o = self.caza_obj
        if o is not None and o not in self.personas:             # se ha quedado atrás y la calle lo ha quitado: vuelve a su sitio
            self.caza_obj = o = None
            self.caza_escolta = []
        if o is None:
            en_zona = self.mundo.barrio(x, y).get("id") == c["barrio"]
            if en_zona and not self.caza_en_zona:
                self.decir(AJ.frase("frases_zona", alias=c["alias"], barrio=c["barrio_nombre"], desc=c["desc"]))
            self.caza_en_zona = en_zona
            if math.hypot(c["x"] - x, c["y"] - y) < AJ("radio_aparece"):
                self._caza_aparece(c)
            return
        if o.muerto or getattr(o, "rendido", False):
            return
        d = o.dist(x, y)
        if not getattr(o, "reaccionado", False) and d < AJ("radio_reacciona"):
            o.reaccionado = True
            if c["peligro"] >= 2 or random.random() * 100 >= AJ("huye_prob"):
                o.hostil, o.estado, o.agresor = True, "ataca", True    # se defiende: lo tuyo ya es defensa propia
                self.decir(AJ.frase("frases_pelea", alias=c["alias"]))
                for e in self.caza_escolta:
                    if not e.muerto:
                        e.hostil, e.estado, e.agresor = True, "ataca", True
            else:
                o.estado, o.t_estado = "huye", 1e9
                o.bloque = None
                self.decir(AJ.frase("frases_huye", alias=c["alias"]))
        if d > AJ("escapa_metros"):
            self._caza_quitar()
            j.caza = None
            self.decir(AJ.frase("frases_escapa", alias=c["alias"]))

    def _caza_aparece(self, c):
        """Llegas cerca de donde está: aparece en la calle, y con él su gente si es peligroso."""
        x, y = c["x"], c["y"]
        f = G.enemigo({"clase": c["clase"]} if G.tipo_enemigo(c["clase"]) else {"tipo": c["alias"], "arma": c["arma"] or "navaja", "salud": c["salud"]})
        if c["arma"]:
            f["arma"] = c["arma"]
        f["salud"] = c["salud"]
        p = G.vestir(Persona("enemigo", *self.mundo.punto_libre(x, y), tr('{nombre}, {alias}').format(nombre=c["nombre"], alias=c["alias"]) if c["nombre"] else c["alias"]), f)
        if c["genero"] == "m" and p.tono < 1.1:                  # la voz, de mujer si es una mujer
            p.tono = random.uniform(1.22, 1.42)
        elif c["genero"] != "m" and p.tono > 1.1:
            p.tono = random.uniform(0.80, 0.98)
        p.salud_entera = p.salud
        p.sospechoso = True                                      # se rinde en vez de caer, como los sospechosos de la policía (agente.py)
        p.caza = True
        p.caza_alias = c["alias"]
        p.tag = "recompensa"
        p.activo = True
        p.hostil, p.estado = False, "quieto"
        p.t_disparo = random.uniform(1.0, 2.0)
        self.personas.append(p)
        self.caza_obj = p
        self.caza_escolta = []
        for k in range(max(0, int(c["peligro"]) - 1) * AJ.entero("escoltas_por_peligro")):
            e = G.vestir(Persona("enemigo", *self.mundo.punto_libre(x + random.uniform(-4, 4), y + random.uniform(-4, 4)), tr('Compinche de {alias}').format(alias=c["alias"])),
                         G.enemigo(G.grupo("maton", tipo=tr("Compinche"), arma="pistola", salud=70)))
            e.nombre = tr('Compinche de {alias}').format(alias=c["alias"])
            e.tag = "recompensa_escolta"
            e.hostil, e.estado, e.activo = False, "quieto", True
            self.personas.append(e)
            self.caza_escolta.append(e)
        self.son("notificacion", cat="interfaz")
        self.decir(AJ.frase("frases_visto", alias=c["alias"], situar=self.situar(p.x, p.y, tr("Está"))))

    def caza_rendido(self, p):
        """¿Es quien buscas y se ha rendido? Para que el aviso de rendirse sea el suyo."""
        return p is self.caza_obj and getattr(p, "caza", False)

    def caza_alto(self):
        """La H junto a quien buscas: le das el alto. A veces basta."""
        o = self.caza_obj
        c = getattr(self.j, "caza", None)
        if o is None or not c or o.muerto or getattr(o, "rendido", False) or self.j.veh:
            return False
        x, y = self.pos()
        if o.dist(x, y) > 18:
            return False
        if self.t - getattr(self, "t_caza_alto", -99.0) < 4.0:
            return True
        self.t_caza_alto = self.t
        armado = self.arma()["tipo"] == "fuego"
        o.alto_dado = getattr(o, "alto_dado", 0) + 1
        prob = AJ("alto_prob") + (AJ("alto_arma") if armado else 0) - 25 * (o.alto_dado - 1) - 15 * (c["peligro"] - 1)
        if random.random() * 100 < prob:
            self.rendir_persona(o, frase=False)
            self.decir(AJ.frase("frases_rinde", alias=c["alias"]))
        else:
            self.decir(AJ.frase("frases_no_obedece", alias=c["alias"]))
            if not getattr(o, "reaccionado", False):
                o.reaccionado = True
                o.estado, o.t_estado, o.bloque = "huye", 1e9, None
        return True

    def caza_intro(self):
        """Intro junto a quien buscas, rendido: le esposas y cobras la recompensa entera."""
        o = self.caza_obj
        c = getattr(self.j, "caza", None)
        if o is None or not c or o.muerto or not getattr(o, "rendido", False) or self.j.veh:
            return False
        if o.dist(*self.pos()) > 6.0:
            return False
        j = self.j
        if o in self.personas:
            self.personas.remove(o)
        self.caza_obj = None
        for e in self.caza_escolta:                              # su gente se dispersa
            if not e.muerto and e in self.personas and not e.hostil:
                self.personas.remove(e)
        self.caza_escolta = []
        j.caza = None
        self._caza_hecho(c["id"])
        j.stats["recompensas_vivos"] = j.stats.get("recompensas_vivos", 0) + 1
        self.son("esposas", cat="interfaz")
        self.decir(AJ.frase("frases_esposas", alias=c["alias"], euros=c["vivo"]), True)
        self.dar_dinero(int(c["vivo"]))
        self.cambiar_ciudadania(AJ("ciudadania_vivo"))
        return True

    def caza_muerto(self, p):
        """Ha caído quien buscabas: se cobra lo de como sea, que es menos, y los vecinos lo ven peor."""
        c = getattr(self.j, "caza", None)
        if p is not self.caza_obj or not c:
            return
        j = self.j
        self.caza_obj = None
        j.caza = None
        self._caza_hecho(c["id"])
        j.stats["recompensas_muertos"] = j.stats.get("recompensas_muertos", 0) + 1
        self.decir(AJ.frase("frases_muerto", alias=c["alias"], euros=c["muerto"]))
        self.dar_dinero(int(c["muerto"]))
        self.cambiar_ciudadania(-AJ("ciudadania_muerto"))
        self.cambiar_reputacion(AJ("reputacion_muerto"))

    def _caza_hecho(self, ident):
        j = self.j
        hechos = dict(getattr(j, "caza_hechos", None) or {})
        hechos[ident] = self.dia
        j.caza_hechos = hechos


def opciones_comisaria(p, l, Menu, Opcion, refrescar=None):
    """El tablón de recompensas en el menú de una comisaría."""
    app = p.app

    def tablon():
        lista = p.caza_tablon()
        if not lista:
            app.decir(tr("Hoy no hay nadie en el tablón. Vuelve mañana."), True)
            return

        def elegir(b):
            def f():
                if p.caza_aceptar(b):
                    for x in [x for x in app.pila if x is not p]:
                        app.cerrar(x)
            return f
        ops = [Opcion(p.caza_ficha_txt(b), elegir(b), ayuda=tr('{desc} Es {peligro}.').format(desc=b.get("desc", ""), peligro=PELIGRO.get(b["peligro"], ""))) for b in lista]
        app.abrir(Menu(app, tr("Tablón de recompensas"), ops, intro=tr("La gente que busca la policía. Vivo se cobra más. F1 en cada uno lee cómo es.")))

    def dejar():
        p.caza_dejar()
        if refrescar:
            refrescar()
    ops = [Opcion(lambda: tr('Tablón de recompensas: {n} buscados hoy').format(n=len(p.caza_tablon())), tablon,
                  ayuda=tr("Trabajo de cazarrecompensas: eliges a alguien que busca la policía y el GPS te lleva al barrio donde se le vio. Allí tienes que encontrarle. "
                        "Vivo se cobra más: dale el alto con la H o redúcele sin matarle hasta que se rinda, y con Intro le esposas. Si cae, cobras menos y los vecinos lo ven peor. "
                        "Con la policía buscándote no te dan ningún encargo."))]
    if getattr(p.j, "caza", None):
        ops.append(Opcion(lambda: p.caza_txt(), ayuda=tr("El encargo que llevas. Intro lo vuelve a leer.")))
        ops.append(Opcion(lambda: tr('Dejar el encargo de {alias}').format(alias=(p.j.caza or {}).get("alias", "")), dejar,
                          ayuda=tr("Devuelves la ficha al tablón, sin castigo. Mañana habrá otros.")))
    return ops
