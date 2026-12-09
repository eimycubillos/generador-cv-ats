"""Califica una vacante contra el perfil base. Pesos: herramientas 25, funciones 25, experiencia 15, formación 12, idiomas 8, blandas 5, ATS 10."""
from diccionario import *

PESOS = {'herramientas': 25, 'funciones': 25, 'experiencia': 15, 'formacion': 12, 'idiomas': 8, 'blandas': 5, 'ats': 10}


def corpus_perfil(p):
    partes = [p['educacion']['titulo'], p['educacion']['area'], *p['perfiles'].values(), *p['herramientas'], *p['funciones'], *p['habilidades_blandas']]
    for e in p['experiencia']:
        partes += [e['cargo']] + [l['texto'] for l in e['logros']] + [t for l in e['logros'] for t in l['tags']]
    return norm(' '.join(partes))


def calificar(req, p):
    d, falt = {}, []   # falt: (categoria, item, puntos_perdidos, accion)
    # herramientas
    n = len(req['herramientas'])
    if n:
        suma = 0
        for h, nivel in req['herramientas'].items():
            need = NIVEL[nivel or 'intermedio']; have = NIVEL.get(p['herramientas'].get(h), 0)
            c = min(1, have / need); suma += c
            if c < 1: falt.append(('herramientas', h, PESOS['herramientas'] / n * (1 - c), 'estudio'))
        d['herramientas'] = PESOS['herramientas'] * suma / n
    else: d['herramientas'] = PESOS['herramientas']
    # funciones
    n = len(req['funciones']); perfil_f = set(p['funciones'])
    if n:
        cub = [f for f in req['funciones'] if f in perfil_f]
        d['funciones'] = PESOS['funciones'] * len(cub) / n
        for f in req['funciones']:
            if f not in perfil_f: falt.append(('funciones', f, PESOS['funciones'] / n, 'estudio'))
    else: d['funciones'] = PESOS['funciones']
    # experiencia
    if req['anios']:
        have = p['anios_experiencia']['seguros' if req['seguros'] else 'datos']; c = min(1, have / req['anios'])
        d['experiencia'] = PESOS['experiencia'] * c
        if c < 1: falt.append(('experiencia', f"{req['anios']} años (tienes {have})", PESOS['experiencia'] * (1 - c), 'estructural'))
    else: d['experiencia'] = PESOS['experiencia']
    # formación
    area = norm(p['educacion']['area'])
    if req['carreras']:
        coincide = any(c in area for c in req['carreras'])
        base = PESOS['formacion'] if coincide else (PESOS['formacion'] * .75 if req['carreras_afines'] else PESOS['formacion'] / 3)
    else: base = PESOS['formacion']
    if req['posgrado']: base *= .5
    d['formacion'] = base
    if base < PESOS['formacion']: falt.append(('formacion', 'carrera/posgrado solicitado', PESOS['formacion'] - base, 'estructural'))
    # idiomas
    if req['ingles']:
        c = min(1, NIVELES_IDIOMA[norm(p['idiomas']['ingles']).lower()] / req['ingles']); d['idiomas'] = PESOS['idiomas'] * c
        if c < 1: falt.append(('idiomas', 'inglés', PESOS['idiomas'] * (1 - c), 'estudio'))
    else: d['idiomas'] = PESOS['idiomas']
    # habilidades blandas
    n = len(req['blandas']); mias = set(p['habilidades_blandas'])
    if n:
        d['blandas'] = PESOS['blandas'] * sum(b in mias for b in req['blandas']) / n
        for b in req['blandas']:
            if b not in mias: falt.append(('blandas', b, PESOS['blandas'] / n, 'cv'))
    else: d['blandas'] = PESOS['blandas']
    # palabras ATS
    n = len(req['ats']); corp = corpus_perfil(p)
    if n:
        pres = [w for w in req['ats'] if w[:6] in corp]
        d['ats'] = PESOS['ats'] * len(pres) / n
        for w in req['ats']:
            if w not in pres: falt.append(('ats', w, PESOS['ats'] / n, 'cv'))
    else: d['ats'] = PESOS['ats']
    total = round(sum(d.values()), 1)
    return {'total': total, 'detalle': {k: round(v, 1) for k, v in d.items()}, 'faltantes': sorted(falt, key=lambda x: -x[2])}
