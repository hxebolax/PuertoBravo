"""La policía de una localidad puede salir en moto o en cuatrimoto (petición de Lishi): un campo más en el
perfil de la policía del mapa, «vehiculo», y la patrulla que sale a la calle en lo que diga su localidad: el coche con
cuatro agentes, el cuatrimoto con cuatro y la moto con dos. Sin el campo, o con «serie», todo como siempre: el coche
patrulla del tipo de agente de los datos."""
import pytest

from juego import gente as G
from juego import mundo as M
from juego import policia_mapa as PM


@pytest.fixture(autouse=True)
def datos_de_serie():
    yield
    M.cargar_datos()


def _empezar(robot):
    p = robot.nueva_partida()
    for k, v in {"sucesos": False, "patrullas_calle": False, "ambulancias": False, "charla_peatones": "nada",
                 "invulnerable": True}.items():
        p.cfg[k] = v
    p.t_evento = 1e9
    p.personas = []
    p.t_poblar = 1e9
    return p


def test_el_perfil_lee_el_vehiculo_y_lo_que_no_conoce_es_lo_de_serie():
    assert PM.perfil(True)["vehiculo"] == "serie"
    assert PM.perfil(False)["vehiculo"] == "serie"
    for cual in ("patrulla", "moto", "cuatrimoto"):
        assert PM.perfil({"vehiculo": cual})["vehiculo"] == cual
    assert PM.perfil({"vehiculo": "avion"})["vehiculo"] == "serie"


def test_sin_perfil_la_patrulla_sigue_saliendo_en_el_coche():
    e = G.agentes_nivel(1)
    assert e["vehiculo"] == "patrulla"
    assert e["ocupantes"] == 4                                  # los de serie: cuatro, como el juego
    assert G.agentes_nivel(1, perfil=PM.perfil(True))["vehiculo"] == "patrulla"
    assert G.agentes_nivel(1, perfil=PM.perfil({"vehiculo": "serie"}))["vehiculo"] == "patrulla"
    assert G.agentes_nivel(1, perfil=PM.perfil({"vehiculo": "patrulla"}))["ocupantes"] == 4


def test_en_moto_van_dos_y_en_el_cuatrimoto_cuatro():
    moto = G.agentes_nivel(1, perfil=PM.perfil({"vehiculo": "moto"}))
    assert moto["vehiculo"] == "moto"
    assert moto["ocupantes"] == 2
    quad = G.agentes_nivel(3, perfil=PM.perfil({"vehiculo": "cuatrimoto"}))
    assert quad["vehiculo"] == "quad"
    assert quad["ocupantes"] == 4


def test_la_patrulla_que_sale_a_la_calle_sale_en_lo_que_diga_su_localidad(robot, monkeypatch):
    p = _empezar(robot)
    monkeypatch.setattr(p.mundo, "perfil_policia", PM.perfil({"vehiculo": "moto"}))
    v = p._crear_patrulla(*p.pos())
    assert v is not None, "no ha salido ninguna patrulla: la prueba no ha mirado lo que dice"
    assert v.modelo["id"] == "moto"


def test_sin_decir_nada_la_patrulla_de_la_calle_sigue_siendo_el_coche(robot, monkeypatch):
    p = _empezar(robot)
    monkeypatch.setattr(p.mundo, "perfil_policia", PM.perfil(True))
    v = p._crear_patrulla(*p.pos())
    assert v is not None, "no ha salido ninguna patrulla: la prueba no ha mirado lo que dice"
    assert v.modelo["id"] == "patrulla"
