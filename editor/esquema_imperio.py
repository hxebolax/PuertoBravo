"""Esquema del editor para los negocios del crimen (1.8.0): la nave de exportación y sus pedidos, el contrabando y sus rutas,
el taller de armas y los pedidos de las bandas, la discoteca y sus opciones, y lo que la bolsa añade: lo que posee cada
empresa, cuánto caen sus acciones y la venta en corto."""
from juego.i18n import tr
from juego import bolsa, desguace, imperio


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_BLANQUEO = {
    "blanqueo_max": (tr("Lo más que se blanquea aquí al día, en euros"), tr("Blanqueo"), tr("Con cero, aquí no se blanquea."), 0, 1000000),
    "blanqueo_comision": (tr("Lo que se pierde al blanquear, por ciento"), tr("Blanqueo"), "", 0, 100),
    "blanqueo_riesgo": (tr("Probabilidad de que Hacienda empiece a preguntar, por ciento"), tr("Blanqueo"), tr("Cada vez que blanqueas aquí."), 0, 100),
}
# clave: (etiqueta, pestaña, ayuda, mínimo, máximo)
NUMEROS = {
    "exportacion": dict({
        "plazas": (tr("Coches que caben en la nave"), tr("General"), tr("Si la nave tiene sus propias plazas en sus datos, valen esas."), 1, 100),
        "pedidos": (tr("Pedidos abiertos a la vez"), tr("General"), "", 0, 30),
        "pedido_dias_min": (tr("Días que dura un pedido, como poco"), tr("General"), "", 1, 60),
        "pedido_dias_max": (tr("Y como mucho"), tr("General"), "", 1, 60),
        "pago_pct": (tr("Lo que pagan por un coche corriente, por ciento de su valor"), tr("Pago"), tr("A esto se suma lo de la rareza, y todo se multiplica por su estado y el precio del día."), 1, 1000),
        "rareza_pct": (tr("Lo que se suma por cada punto de rareza, por ciento"), tr("Pago"), tr("Un coche de rareza 3 con 40 paga 120 puntos más."), 0, 1000),
        "estado_min": (tr("Estado mínimo para que lo acepten, por ciento"), tr("Pago"), "", 0, 100),
        "mercado_min": (tr("Precio del día, como poco, por ciento"), tr("Pago"), tr("Cada día los de fuera pagan un poco más o un poco menos."), 1, 500),
        "mercado_max": (tr("Y como mucho"), tr("Pago"), "", 1, 500),
        "inspeccion_base": (tr("Probabilidad de inspección al embarcar, por ciento"), tr("Inspección"), "", 0, 100),
        "inspeccion_coche": (tr("Lo que sube por cada coche de la carga"), tr("Inspección"), "", 0, 100),
        "inspeccion_calor": (tr("Lo que sube por cada punto de envíos seguidos"), tr("Inspección"), tr("Cada envío suma puntos, que se van perdiendo con los días."), 0, 100),
        "calor_envio": (tr("Puntos que suma cada envío"), tr("Inspección"), "", 0, 100),
        "calor_baja": (tr("Puntos que se pierden cada día"), tr("Inspección"), "", 0, 100),
        "soborno_pct": (tr("Lo que cuesta untar al inspector, por ciento del valor de la carga"), tr("Inspección"), "", 0, 100),
        "soborno_quita": (tr("Cuánto baja el riesgo al untarle, por ciento"), tr("Inspección"), "", 0, 100),
        "decomiso_busqueda": (tr("Nivel de búsqueda si te pillan"), tr("Consecuencias"), "", 0, 5),
        "precinto_dias": (tr("Días que queda precintada la nave"), tr("Consecuencias"), "", 0, 60),
        "prestigio_pillado": (tr("Prestigio entre los vecinos que se pierde si te pillan"), tr("Consecuencias"), "", 0, 100),
        "fama_envio": (tr("Fama en la calle que da cada envío"), tr("Consecuencias"), "", 0, 20),
        "envio_horas": (tr("Horas que pasan al embarcar"), tr("General"), "", 0, 24),
    }, **_BLANQUEO),
    "contrabando": dict({
        "rutas_dia": (tr("Rutas que hay cada día"), tr("General"), "", 1, 20),
        "almacen_tope": (tr("Cajas que caben en el almacén"), tr("General"), "", 1, 1000),
        "venta_lote": (tr("Cajas que se venden de una vez"), tr("General"), "", 1, 100),
        "mercado_min": (tr("Precio del día, como poco, por ciento"), tr("General"), tr("El precio de cada caja cambia cada día."), 1, 500),
        "mercado_max": (tr("Y como mucho"), tr("General"), "", 1, 500),
        "vigia_cada": (tr("Segundos entre una mirada y otra de los guardacostas"), tr("Guardacostas"), tr("Cada vez, la probabilidad de que te vean es el riesgo de la ruta."), 1, 120),
        "dia_pct": (tr("De día te ven más: por ciento del riesgo"), tr("Guardacostas"), "", 0, 1000),
        "lluvia_pct": (tr("Con lluvia te ven menos: por ciento del riesgo"), tr("Guardacostas"), "", 0, 1000),
        "rapido_pct": (tr("Yendo deprisa te oyen más: por ciento del riesgo"), tr("Guardacostas"), "", 0, 1000),
        "rapido_vel": (tr("Desde qué velocidad cuenta como deprisa, en metros por segundo"), tr("Guardacostas"), "", 0, 100),
        "gc_dist": (tr("Metros a los que aparece la patrullera"), tr("Guardacostas"), "", 10, 2000),
        "gc_vel": (tr("Velocidad de la patrullera, en metros por segundo"), tr("Guardacostas"), tr("Una lancha rápida corre más; una barca de pesca, menos."), 1, 100),
        "gc_atrapa": (tr("Metros a los que te alcanza"), tr("Guardacostas"), "", 1, 500),
        "gc_escapa": (tr("Metros a los que te pierde"), tr("Guardacostas"), "", 10, 5000),
        "gc_tope": (tr("Segundos que te persigue antes de rendirse"), tr("Guardacostas"), "", 1, 600),
        "radar_seg": (tr("Segundos volando alto para que te vea el radar"), tr("Radar y controles"), "", 1, 120),
        "radar_nivel": (tr("Nivel de búsqueda si te ve el radar"), tr("Radar y controles"), "", 1, 5),
        "control_prob": (tr("Probabilidad de un control al cambiar de localidad por carretera, por ciento"), tr("Radar y controles"), "", 0, 100),
        "control_nivel": (tr("Nivel de búsqueda en un control"), tr("Radar y controles"), "", 1, 5),
        "decomiso_multa": (tr("Multa si te pillan los guardacostas, en euros"), tr("Consecuencias"), "", 0, 1000000),
        "decomiso_busqueda": (tr("Nivel de búsqueda si te pillan"), tr("Consecuencias"), "", 0, 5),
        "redada_base": (tr("Probabilidad de redada cada noche, por ciento"), tr("Consecuencias"), tr("Solo con cajas guardadas."), 0, 100),
        "redada_caja": (tr("Lo que sube por cada caja guardada"), tr("Consecuencias"), "", 0, 100),
        "redada_calor": (tr("Lo que sube por cada punto de viajes seguidos"), tr("Consecuencias"), "", 0, 100),
        "calor_viaje": (tr("Puntos que suma cada viaje"), tr("Consecuencias"), "", 0, 100),
        "calor_baja": (tr("Puntos que se pierden cada día"), tr("Consecuencias"), "", 0, 100),
        "redada_multa": (tr("Multa de una redada, en euros"), tr("Consecuencias"), "", 0, 1000000),
        "prestigio_redada": (tr("Prestigio que se pierde en una redada"), tr("Consecuencias"), "", 0, 100),
        "fama_viaje": (tr("Fama en la calle que da cada viaje"), tr("Consecuencias"), "", 0, 20),
    }, **_BLANQUEO),
    "taller_armas": dict({
        "material_precio": (tr("Precio de un lote de material, en euros"), tr("General"), "", 0, 100000),
        "material_por_arma": (tr("Lotes de material por arma"), tr("General"), "", 1, 100),
        "produccion_dia": (tr("Armas que fabrica cada noche, como mucho"), tr("General"), "", 0, 100),
        "material_tope": (tr("Lotes de material que caben"), tr("General"), "", 1, 1000),
        "armas_tope": (tr("Armas que caben en el taller"), tr("General"), "", 1, 1000),
        "pedidos": (tr("Pedidos de las bandas a la vez"), tr("Pedidos"), "", 0, 20),
        "pedido_dias": (tr("Días que dura un pedido"), tr("Pedidos"), "", 1, 60),
        "emboscada_prob": (tr("Probabilidad de que la entrega sea una trampa, por ciento"), tr("Pedidos"), "", 0, 100),
        "policia_prob": (tr("Probabilidad de que aparezca la policía, por ciento"), tr("Pedidos"), "", 0, 100),
        "rep_banda": (tr("Lo que te aprecia más la banda al entregar"), tr("Pedidos"), "", 0, 100),
        "fama_entrega": (tr("Fama en la calle que da cada entrega"), tr("Pedidos"), "", 0, 20),
        "suelto_precio_pct": (tr("Precio de las armas sueltas, por ciento del de los pedidos"), tr("Pedidos"), "", 1, 500),
        "suelto_calor": (tr("Puntos de ruido por cada arma suelta"), tr("Pedidos"), "", 0, 100),
        "suelto_lote": (tr("Armas que se venden sueltas de una vez"), tr("Pedidos"), "", 1, 100),
        "redada_base": (tr("Probabilidad de redada cada noche, por ciento"), tr("Redadas"), "", 0, 100),
        "redada_calor": (tr("Lo que sube por cada punto de ruido"), tr("Redadas"), tr("Cada arma vendida suma ruido, que se va perdiendo con los días."), 0, 100),
        "calor_venta": (tr("Puntos de ruido por cada arma de un pedido"), tr("Redadas"), "", 0, 100),
        "calor_baja": (tr("Puntos de ruido que se pierden cada día"), tr("Redadas"), "", 0, 100),
        "redada_multa": (tr("Multa de una redada, en euros"), tr("Redadas"), "", 0, 1000000),
        "redada_busqueda": (tr("Nivel de búsqueda de una redada"), tr("Redadas"), "", 0, 5),
        "precinto_dias": (tr("Días que queda precintado el taller"), tr("Redadas"), "", 0, 60),
        "prestigio_redada": (tr("Prestigio que se pierde en una redada"), tr("Redadas"), "", 0, 100),
    }, **_BLANQUEO),
    "discoteca": dict({
        "fama_inicial": (tr("Fama con la que empieza, de 0 a 100"), tr("General"), "", 0, 100),
        "fama_decae": (tr("Fama que pierde cada noche"), tr("General"), tr("Un DJ y las promociones la suben."), 0, 100),
        "ingreso_fama": (tr("Lo que cambia la caja con la fama, por ciento"), tr("General"), tr("Con 80, una discoteca con toda la fama da un 80 por ciento más que el negocio de base, y una sin ninguna, un 80 menos."), 0, 500),
        "moda_pct": (tr("Lo que da de más la música de moda, por ciento"), tr("General"), "", 0, 500),
        "moda_dias": (tr("Días que dura una moda"), tr("General"), "", 1, 60),
        "incidente_prob": (tr("Probabilidad de una pelea cada noche sin seguridad, por ciento"), tr("Incidentes"), tr("La seguridad la baja en su tanto por ciento."), 0, 100),
        "incidente_fama": (tr("Fama que se pierde con una pelea"), tr("Incidentes"), "", 0, 100),
        "redada_prob": (tr("Probabilidad de redada cada noche, por ciento"), tr("Incidentes"), "", 0, 100),
        "redada_multa": (tr("Multa de una redada, en euros"), tr("Incidentes"), "", 0, 1000000),
        "prestigio_redada": (tr("Prestigio que se pierde si encuentran algo en el sótano"), tr("Incidentes"), "", 0, 100),
        "sotano_tope": (tr("Cajas y armas que caben en el sótano"), tr("General"), "", 0, 1000),
    }, **_BLANQUEO),
}
# clave: (etiqueta, huecos)
FRASES = {
    "exportacion": {"frases_dejar": (tr("Metes un coche en la nave"), "{modelo}, {estado}"), "frases_no_pedido": (tr("Ese coche no lo ha pedido nadie"), "{modelo}"),
                    "frases_lleno": (tr("La nave está llena"), ""), "frases_embarque": (tr("Sale el contenedor"), "{n}"), "frases_pago": (tr("Pagan la carga"), "{euros}"),
                    "frases_inspeccion": (tr("Inspección de aduanas"), ""), "frases_soborno": (tr("Untas al inspector"), ""), "frases_precinto": (tr("La nave está precintada"), "{dias}")},
    "contrabando": {"frases_carga": (tr("Te pasan la carga"), "{n}, {mercancia}"), "frases_guardacostas": (tr("Te ven los guardacostas"), ""),
                    "frases_gc_cerca": (tr("La patrullera se acerca"), "{metros}"), "frases_gc_pierde": (tr("La patrullera te pierde"), ""),
                    "frases_gc_atrapa": (tr("La patrullera te alcanza"), "{multa}"), "frases_radar": (tr("Te ve el radar"), ""), "frases_control": (tr("Un control de carretera"), ""), "frases_control_oculto": (tr("Un control de carretera que no encuentra la carga, por el compartimento oculto"), ""),
                    "frases_descarga": (tr("Descargas en el almacén"), "{n}, {total}"), "frases_venta": (tr("Vendes cajas"), "{n}, {euros}"),
                    "frases_redada": (tr("Redada en el almacén"), "{lugar}, {n}, {multa}")},
    "taller_armas": {"frases_produccion": (tr("El taller fabrica"), "{n}, {total}"), "frases_sin_material": (tr("El taller se queda sin material"), ""),
                     "frases_entrega": (tr("Entregas un pedido"), "{banda}, {n}, {euros}"), "frases_emboscada": (tr("La entrega es una trampa"), "{banda}"),
                     "frases_policia": (tr("Aparece la policía en la entrega"), ""), "frases_redada": (tr("Redada en el taller"), "{lugar}, {n}, {multa}"),
                     "frases_suelto": (tr("Vendes armas sueltas"), "{n}, {euros}")},
    "discoteca": {"frases_noche": (tr("Cómo ha ido la noche"), "{lugar}, {gente}, {euros}"), "frases_incidente": (tr("Una pelea sin seguridad"), "{lugar}"),
                  "frases_incidente_parado": (tr("La seguridad para una pelea"), "{lugar}"), "frases_moda": (tr("La música de moda"), "{musica}"),
                  "frases_promo": (tr("Empieza una promoción"), "{lugar}, {promo}"), "frases_redada": (tr("Redada en la discoteca"), "{lugar}, {multa}")},
}
TITULOS = {"exportacion": tr("Exportar coches: la nave del puerto"), "contrabando": tr("Contrabando por mar y aire: números y frases"),
           "taller_armas": tr("El taller de armas: números y frases"), "discoteca": tr("La discoteca: números y frases")}


def _campos(seccion):
    aj = imperio.AJUSTES[seccion]
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero. Nada de esto cuenta en un servidor en línea."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = NUMEROS[seccion][k]
        entero = float(serie).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, defecto=int(serie) if entero else serie,
                        **({} if grupo == tr("General") else {"grupo": grupo})))
    for k in aj._l:
        e, huecos = FRASES[seccion][k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar.") + (" " + tr("Huecos: ") + huecos + "." if huecos else ""), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_exportacion": {"titulo": TITULOS["exportacion"], "resumen": lambda d: tr('{get} coches en la nave; inspección del {get2} por ciento').format(get=d.get("plazas", 6), get2=d.get("inspeccion_base", 8)),
                           "campos": _campos("exportacion")},
    "encargo_exportacion": {"titulo": tr("Pedido de exportación"), "resumen": lambda d: tr('{get}, rareza {get2}').format(get=d.get("modelo", "?"), get2=d.get("rareza", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra sin espacios.")),
        c("modelo", tr("El coche que piden"), "ref", req=True, ref="modelo"),
        c("rareza", tr("Rareza, de 0 a 3"), "entero", tr("Cuanto más raro, más pagan, según los números de la nave."), minimo=0, maximo=3, defecto=0),
        c("peso", tr("Cuánto sale este pedido"), "decimal", tr("En proporción a los demás: con 10 sale cinco veces más que con 2. Con cero, nunca."), minimo=0, maximo=1000, defecto=5),
        c("desc", tr("Quién lo pide y para qué"), "largo", tr("Se lee en la lista de pedidos.")),
    ]},
    "ajuste_contrabando": {"titulo": TITULOS["contrabando"], "resumen": lambda d: tr('{get} rutas al día; caben {get2} cajas').format(get=d.get("rutas_dia", 3), get2=d.get("almacen_tope", 60)),
                           "campos": _campos("contrabando")},
    "ruta_contrabando": {"titulo": tr("Ruta de contrabando"), "resumen": lambda d: tr('{get}, por {get2}').format(get=d.get("nombre", "?"), get2=d.get("medio", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra sin espacios.")),
        c("nombre", tr("Nombre"), req=True),
        c("medio", tr("Por dónde llega"), "opcion", tr("Por mar te ven los guardacostas; por aire, el radar si vuelas alto, y los controles si vas por carretera."), req=True, defecto="mar",
          ops=[("mar", tr("Por mar: un barco espera en el mar")), ("aire", tr("Por aire: una avioneta deja la carga en una pista"))]),
        c("recogida", tr("Dónde se recoge"), "ref", tr("Un lugar del mar o una pista escondida. Los de serie son del tipo escondite."), req=True, ref="lugar"),
        c("cajas_min", tr("Cajas, como poco"), "entero", minimo=1, maximo=1000, defecto=3, grupo=tr("Carga")),
        c("cajas_max", tr("Cajas, como mucho"), "entero", minimo=1, maximo=1000, defecto=6, grupo=tr("Carga")),
        c("valor_min", tr("Lo que vale cada caja, como poco, en euros"), "entero", minimo=0, maximo=100000, defecto=250, grupo=tr("Carga")),
        c("valor_max", tr("Y como mucho"), "entero", minimo=0, maximo=100000, defecto=400, grupo=tr("Carga")),
        c("mercancia", tr("Qué llevan las cajas"), ayuda=tr("En minúsculas, como va a media frase: tabaco sin precinto.")),
        c("riesgo", tr("Riesgo de que te vean los guardacostas, por ciento"), "decimal", tr("En cada mirada. Solo cuenta por mar."), minimo=0, maximo=100, defecto=15),
        c("desde", tr("Desde qué hora se mueve"), "entero", minimo=0, maximo=23, defecto=22, grupo=tr("Horario")),
        c("hasta", tr("Hasta qué hora"), "entero", tr("Si es menor que la de antes, pasa por la medianoche. Con la misma, a cualquier hora."), minimo=0, maximo=24, defecto=5, grupo=tr("Horario")),
        c("desc", tr("Descripción"), "largo", tr("Se dice al salir a por la carga.")),
    ]},
    "ajuste_taller_armas": {"titulo": TITULOS["taller_armas"], "resumen": lambda d: tr('Hasta {get} armas por noche').format(get=d.get("produccion_dia", 3)), "campos": _campos("taller_armas")},
    "pedido_armas": {"titulo": tr("Pedido de armas de una banda"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("banda", "?"), get2=d.get("arma", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra sin espacios.")),
        c("banda", tr("La banda que lo pide"), req=True, ayuda=tr("Su nombre, como en la sección Bandas: Los Calaveras. Al entregar, esa banda te aprecia más.")),
        c("arma", tr("El arma que piden"), "ref", tr("Solo da nombre al pedido: el taller fabrica armas sin marca."), ref="arma"),
        c("n_min", tr("Cuántas, como poco"), "entero", minimo=1, maximo=100, defecto=2),
        c("n_max", tr("Cuántas, como mucho"), "entero", minimo=1, maximo=100, defecto=4),
        c("precio", tr("Lo que pagan por cada una, en euros"), "entero", tr("Cada día varía un poco."), minimo=0, maximo=100000, defecto=500),
        c("desc", tr("Para qué las quieren"), "largo"),
    ]},
    "ajuste_discoteca": {"titulo": TITULOS["discoteca"], "resumen": lambda d: tr('Empieza con {get} de fama y pierde {get2} cada noche').format(get=d.get("fama_inicial", 40), get2=d.get("fama_decae", 3)),
                         "campos": _campos("discoteca")},
    "opcion_discoteca": {"titulo": tr("Opción de la discoteca"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("tipo", "?"), get2=d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra sin espacios. Las músicas se nombran por él en los DJ.")),
        c("tipo", tr("Qué es"), "opcion", req=True, recarga=True, defecto="dj",
          ops=[("dj", tr("Un DJ que se contrata")), ("seguridad", tr("Una seguridad que se contrata")), ("musica", tr("Una música que se puede poner")), ("promocion", tr("Una promoción que se paga"))]),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Las músicas y las promociones, en minúsculas, como van a media frase.")),
        c("desc", tr("Descripción"), "largo"),
        c("coste", tr("Lo que cuesta, en euros"), "entero", tr("Un DJ o una seguridad, cada noche; una promoción, una vez."), minimo=0, maximo=1000000, defecto=0, si=lambda d: d.get("tipo") != "musica"),
        c("fama", tr("Fama que suma cada noche"), "decimal", minimo=-100, maximo=100, defecto=0, si=lambda d: d.get("tipo") in ("dj", "promocion")),
        c("musicas", tr("Las músicas que mejor pincha"), "textos", tr("Una por línea, con el identificador de la música. Si la que suena es de estas, suma algo más de fama."), si=lambda d: d.get("tipo") == "dj"),
        c("seguridad", tr("Cuánto protege, de 0 a 100"), "decimal", tr("Baja en su tanto por ciento las peleas, y en la mitad las redadas."), minimo=0, maximo=100, defecto=50, si=lambda d: d.get("tipo") == "seguridad"),
        c("dias", tr("Días que dura"), "entero", minimo=1, maximo=60, defecto=3, si=lambda d: d.get("tipo") == "promocion"),
        c("publico", tr("Gente de más que trae, por ciento"), "decimal", tr("Puede ser negativo: menos gente."), minimo=-100, maximo=500, defecto=0, si=lambda d: d.get("tipo") == "musica"),
    ]},
}
SECCIONES = [("exportacion", TITULOS["exportacion"], "ajuste_exportacion"), ("encargos_exportacion", tr("Pedidos de exportación de coches"), "encargo_exportacion"),
             ("contrabando", TITULOS["contrabando"], "ajuste_contrabando"), ("rutas_contrabando", tr("Rutas de contrabando"), "ruta_contrabando"),
             ("taller_armas", TITULOS["taller_armas"], "ajuste_taller_armas"), ("pedidos_armas", tr("Pedidos de armas de las bandas"), "pedido_armas"),
             ("discoteca", TITULOS["discoteca"], "ajuste_discoteca"), ("discoteca_opciones", tr("La discoteca: DJ, seguridad, músicas y promociones"), "opcion_discoteca")]
TIPOS_LUGAR = [("exportacion", tr("Nave de exportación de coches, negocio del crimen")), ("contrabando", tr("Almacén de contrabando, negocio del crimen")),
               ("taller_armas", tr("Taller oculto de armas, negocio del crimen")), ("escondite", tr("Escondite donde se recoge el contrabando"))]

# Lo que la bolsa añade (1.8.0): cuánto caen las acciones, la venta en corto y el sabotaje; y de cada empresa, lo que posee.
_BOLSA_NUMEROS = {
    "caida_atraco_min": (tr("Lo que cae una empresa si atracan uno de sus locales, por ciento, como poco"), 0, 90),
    "caida_atraco_max": (tr("Y como mucho"), 0, 90),
    "caida_banco_min": (tr("Lo que cae si dan un golpe a uno de sus bancos, como poco"), 0, 90),
    "caida_banco_max": (tr("Y como mucho"), 0, 90),
    "caida_sabotaje_min": (tr("Lo que cae si sabotean uno de sus camiones, como poco"), 0, 90),
    "caida_sabotaje_max": (tr("Y como mucho"), 0, 90),
    "caida_negocio_min": (tr("Lo que cae si destrozan uno de sus locales, como poco"), 0, 90),
    "caida_negocio_max": (tr("Y como mucho"), 0, 90),
    "rival_pct": (tr("Lo que sube su rival, por ciento de lo que cae ella"), 0, 500),
    "golpe_repite_pct": (tr("Un segundo golpe el mismo día cae este por ciento del anterior"), 0, 100),
    "corto_garantia": (tr("Garantía de una venta en corto, por ciento de lo vendido"), 1, 100),
    "corto_interes": (tr("Lo que cuesta cada día la venta en corto, por ciento"), 0, 50),
    "corto_tope": (tr("Acciones que se pueden vender en corto de cada empresa"), 0, 100000),
    "corto_cierre": (tr("El banco la cierra al perder este por ciento de la garantía"), 1, 100),
    "sabotaje_busqueda": (tr("Nivel de búsqueda de un sabotaje"), 0, 5),
    "sabotaje_fama": (tr("Fama en la calle que da un sabotaje"), 0, 20),
    "sabotaje_prestigio": (tr("Prestigio entre los vecinos que quita un sabotaje"), 0, 100),
    "sabotaje_paga_min": (tr("Lo que te paga la competencia por un sabotaje, como poco"), 0, 100000),
    "sabotaje_paga_max": (tr("Y como mucho"), 0, 100000),
    "camion_limite": (tr("Segundos para alcanzar el camión antes de que llegue"), 10, 1200),
}
_BOLSA_FRASES = {
    "frases_caida_atraco": tr("Una por línea, con {empresa}, {lugar} y {pct}."), "frases_caida_banco": tr("Una por línea, con {empresa}, {lugar} y {pct}."),
    "frases_caida_sabotaje": tr("Una por línea, con {empresa} y {pct}."), "frases_caida_negocio": tr("Una por línea, con {empresa}, {lugar} y {pct}."),
    "frases_rival": tr("Una por línea, con {empresa}, la que sube, {otra}, la que cae, y {pct}."), "frases_corto_cierre": tr("Una por línea, con {empresa}."),
}
_BOLSA_ETIQUETAS = {"frases_caida_atraco": tr("Noticia: atracan uno de sus locales"), "frases_caida_banco": tr("Noticia: golpe a uno de sus bancos"),
                    "frases_caida_sabotaje": tr("Noticia: sabotean sus camiones"), "frases_caida_negocio": tr("Noticia: destrozan uno de sus locales"),
                    "frases_rival": tr("Noticia: su rival sube"), "frases_corto_cierre": tr("El banco cierra tu venta en corto")}
CAMPOS_EMPRESA = [
    c("locales", tr("Sus locales y sus bancos"), "refs", tr("Atracarlos, dar un golpe a sus bancos o destrozarlos hace caer sus acciones. Desde ellos se pueden sabotear sus camiones."), ref="lugar"),
    c("camiones", tr("De dónde salen sus camiones"), "refs", tr("Junto a estos sitios aparecen sus camiones cuando alguien los sabotea."), ref="lugar"),
    c("modelo_camion", tr("En qué van sus camiones"), "ref", ref="modelo"),
    c("rival", tr("Su rival"), ayuda=tr("El identificador de otra empresa: cuando esta cae, su rival sube.")),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    # el lugar: los tipos nuevos, el precio de los que se compran, las plazas de la nave y la discoteca
    tipo = next(x for x in esquemas["lugar"]["campos"] if x["k"] == "tipo")
    tipo["ops"].extend(t for t in TIPOS_LUGAR if t[0] not in dict(tipo["ops"]))        # la misma lista que TIPOS_LUGAR del esquema
    precio = next(x for x in esquemas["lugar"]["campos"] if x["k"] == "precio")
    antes = precio.get("si")
    precio["si"] = lambda d, antes=antes: d.get("tipo") in imperio.TIPOS or (antes(d) if antes else True)
    pos = next(k for k, x in enumerate(esquemas["lugar"]["campos"]) if x["k"] == "precio") + 1
    esquemas["lugar"]["campos"][pos:pos] = [
        c("plazas", tr("Coches que caben en la nave"), "entero", tr("Sin valor, los de la sección Exportar coches."), minimo=1, maximo=100, si=lambda d: d.get("tipo") == "exportacion"),
        c("discoteca", tr("Es una discoteca que se dirige"), "si_no", tr("Con sí, quien la compre elige DJ, seguridad, música y promociones, y tiene un sótano para guardar género."), si=lambda d: d.get("tipo") == "negocio")]
    # la bolsa
    bol = esquemas["ajuste_bolsa"]["campos"]
    for k, (e, minimo, maximo) in _BOLSA_NUMEROS.items():
        serie = bolsa.AJ._n[k]
        entero = float(serie).is_integer()
        bol.append(c(k, e, "entero" if entero else "decimal", minimo=minimo, maximo=maximo, defecto=int(serie) if entero else serie, grupo=tr("Lo que haces")))
    for k, ayuda in _BOLSA_FRASES.items():
        bol.append(c(k, _BOLSA_ETIQUETAS[k], "textos", ayuda, grupo=tr("Frases")))
    esquemas["empresa_bolsa"]["campos"] += [dict(x) for x in CAMPOS_EMPRESA]
    # el desguace: los modelos de sus encargos
    esquemas["ajuste_desguace"]["campos"].append(c("modelos_encargo", tr("Modelos que piden los encargos de coche"), "refs", tr("Los que te puede pedir el desguace. Para pedidos más grandes, la nave de exportación."),
                                                   ref="modelo", grupo=tr("Desguace")))
    pos = next(k for k, x in enumerate(secciones) if x[0] == "bolsa_empresas") + 1
    secciones[pos:pos] = SECCIONES


assert set(desguace.AJ._l) >= {"modelos_encargo"}
