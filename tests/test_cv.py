import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'src'))
import yaml, pytest
from lector_vacante import leer_archivo, analizar
from calificador import calificar, PESOS
from generar_cv import ordenar_logros, generar

perfil = yaml.safe_load(open(R / 'data/perfil_eimy.yaml', encoding='utf-8'))
def calif(nombre): return calificar(analizar(leer_archivo(R / 'data/vacantes' / nombre)['texto']), perfil)

def test_pesos_suman_100():
    assert sum(PESOS.values()) == 100

def test_vacante_afin_supera_78():
    assert calif('01_analitica_andina.txt')['total'] >= 78

def test_vacante_lejana_no_llega():
    assert calif('06_retail_ciencia.txt')['total'] < 78

def test_plantilla_vacia_se_omite(tmp_path):
    f = tmp_path / 'v.txt'; f.write_text('EMPRESA: X\nCARGO: Y\nSALARIO: 1\nLINK:\nsolo diez palabras aqui', encoding='utf-8')
    with pytest.raises(ValueError): leer_archivo(f)

def test_link_se_toma_del_texto(tmp_path):
    f = tmp_path / 'v.txt'; f.write_text('EMPRESA: X\nCARGO: Y\nSALARIO: 1\nLINK:\n' + 'palabra ' * 25 + 'https://example.com/z', encoding='utf-8')
    assert leer_archivo(f)['link'] == 'https://example.com/z'

def test_logros_literales_y_sin_inventar():
    req = analizar(leer_archivo(R / 'data/vacantes/01_analitica_andina.txt')['texto'])
    originales = {l['texto'] for e in perfil['experiencia'] for l in e['logros']}
    for e in perfil['experiencia']:
        assert {l['texto'] for l in ordenar_logros(e['logros'], req)} == {l['texto'] for l in e['logros']}
        assert {l['texto'] for l in e['logros']} <= originales

def test_titulo_no_lleva_cargo_ni_empresa(tmp_path):
    v = leer_archivo(R / 'data/vacantes/02_corredora_bi.txt'); req = analizar(v['texto'])
    from pypdf import PdfReader
    out = generar(perfil, req, tmp_path)
    txt = ' '.join(p.extract_text() for p in PdfReader(out).pages)
    assert v['empresa'] not in txt and v['cargo'] not in txt

def test_mejoras_suman_exacto():
    r = calif('07_riesgos_operativos.txt')
    perdido = sum(f[2] for f in r['faltantes'])
    assert abs(r['total'] + perdido - 100) < 0.2
