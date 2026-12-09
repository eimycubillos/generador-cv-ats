"""Diccionarios de herramientas, funciones y habilidades (texto normalizado: minúsculas, sin tildes)."""
import re, unicodedata

NIVEL = {'basico': .5, 'intermedio': .8, 'avanzado': 1.0}
HERRAMIENTAS = {'excel': ['excel'], 'sql': ['sql'], 'power bi': ['power bi', 'powerbi'], 'dax': ['dax'], 'python': ['python'],
                'tableau': ['tableau'], 'sap': ['sap'], 'r': ['r'], 'machine learning': ['machine learning', 'aprendizaje automatico'],
                'etl': ['etl'], 'git': ['git'], 'looker': ['looker']}
FUNCIONES = {'dashboards': ['dashboard', 'tablero'], 'reportes': ['reporte', 'informe'], 'validacion de datos': ['validacion de datos', 'validar datos'],
             'siniestralidad': ['siniestralidad', 'siniestros'], 'conciliacion': ['conciliacion'], 'automatizacion': ['automatizacion', 'automatizar'],
             'seguimiento de cartera': ['seguimiento de cartera', 'cartera'], 'limpieza de datos': ['limpieza de datos', 'depuracion'],
             'modelado de datos': ['modelado'], 'planeacion de demanda': ['planeacion de demanda', 'demanda'], 'inventarios': ['inventario'],
             'modelos predictivos': ['modelos predictivos', 'predictivo'], 'experimentacion': ['experimentacion']}
BLANDAS = {'comunicacion': ['comunicacion'], 'trabajo en equipo': ['trabajo en equipo'], 'liderazgo': ['liderazgo'],
           'proactividad': ['proactiv'], 'orden': ['orden']}
CARRERAS = {'ingenieria': ['ingenieria'], 'estadistica': ['estadistica'], 'economia': ['economia'], 'administracion': ['administracion'],
            'ciencias de datos': ['ciencias de datos'], 'sistemas': ['sistemas']}
TIPOS = {'seguros': ['seguro', 'siniestr', 'poliza', 'prima', 'suscripcion'],
         'finanzas': ['banco', 'financ', 'cartera', 'conciliacion', 'credito'],
         'operaciones': ['logist', 'inventario', 'supply', 'operacion']}
NIVELES_IDIOMA = {'a1': 1, 'a2': 2, 'b1': 3, 'b2': 4, 'c1': 5, 'c2': 6}
STOP = set("""para como desde entre sobre sus del las los una uno unos unas con por que son ser este esta estos estas
buscamos requisitos requisito experiencia conocimiento conocimientos realizar garantizar elaborar areas area equipo
cargo analista manejo dominio buena buen bueno carreras afines requerido requeridos""".split())


def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')


def aparece(texto_norm, sinonimo, prefijo=False):
    pat = rf'\b{re.escape(sinonimo)}' + ('' if prefijo else r'\b')
    return re.search(pat, texto_norm) is not None

DISPLAY = {'sql': 'SQL', 'power bi': 'Power BI', 'dax': 'DAX', 'etl': 'ETL', 'sap': 'SAP', 'r': 'R', 'git': 'Git', 'excel': 'Excel', 'python': 'Python',
           'validacion de datos': 'Validación de datos', 'conciliacion': 'Conciliación', 'automatizacion': 'Automatización',
           'limpieza de datos': 'Limpieza de datos', 'seguimiento de cartera': 'Seguimiento de cartera', 'siniestralidad': 'Siniestralidad',
           'dashboards': 'Dashboards', 'reportes': 'Reportes', 'modelado de datos': 'Modelado de datos'}
