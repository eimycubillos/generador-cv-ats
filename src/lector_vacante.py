"""Extrae requisitos de una vacante en texto. Formato: cabecera EMPRESA/CARGO/SALARIO/LINK + texto libre."""
import re
from collections import Counter
from diccionario import *


def leer_archivo(path):
    cab, cuerpo = {}, []
    for linea in open(path, encoding='utf-8').read().splitlines():
        m = re.match(r'(EMPRESA|CARGO|SALARIO|LINK):\s*(.*)', linea)
        if m and len(cab) < 4: cab[m.group(1).lower()] = m.group(2).strip()
        else: cuerpo.append(linea)
    cab['texto'] = '\n'.join(cuerpo).strip()
    if not cab['texto'] or len(cab['texto'].split()) < 20:
        raise ValueError(f'Plantilla vacía o muy corta (<20 palabras): {path}')
    if not cab.get('link'):
        m = re.search(r'https?://\S+', cab['texto']); cab['link'] = m.group(0) if m else ''
    return cab


def analizar(texto):
    t = norm(texto)
    herr = {}
    for h, sins in HERRAMIENTAS.items():
        for s in sins:
            m = re.search(rf'\b{re.escape(s)}\b(.{{0,14}})', t)
            if m:
                ctx = m.group(1)
                nivel = 'avanzado' if 'avanzad' in ctx else 'basico' if 'basic' in ctx else 'intermedio' if 'intermedi' in ctx else None
                herr[h] = nivel; break
    func = [f for f, sins in FUNCIONES.items() if any(aparece(t, s, prefijo=True) for s in sins)]
    blandas = [b for b, sins in BLANDAS.items() if any(aparece(t, s, prefijo=True) for s in sins)]
    carreras = [c for c, sins in CARRERAS.items() if any(aparece(t, s, prefijo=True) for s in sins)]
    m = re.search(r'(\d+)\s*anos?\s*de\s*experiencia', t) or re.search(r'(\d+)\s*anos', t)
    anios = int(m.group(1)) if m else None
    nivel_ing = None
    if 'ingles' in t:
        m = re.search(r'\b(a1|a2|b1|b2|c1|c2)\b', t)
        nivel_ing = NIVELES_IDIOMA[m.group(1)] if m else (5 if 'avanzad' in t[t.find('ingles'):t.find('ingles') + 25] else None)
    posgrado = any(k in t for k in ('maestria', 'magister', 'especializacion', 'posgrado'))
    palabras = [w for w in re.findall(r'[a-z]{5,}', t) if w not in STOP]
    ats = [w for w, _ in Counter(palabras).most_common(15)]
    tipo = max(TIPOS, key=lambda k: sum(t.count(w) for w in TIPOS[k])) if any(t.count(w) for ws in TIPOS.values() for w in ws) else 'datos'
    return {'herramientas': herr, 'funciones': func, 'blandas': blandas, 'carreras': carreras, 'anios': anios,
            'ingles': nivel_ing, 'posgrado': posgrado, 'ats': ats, 'tipo': tipo, 'carreras_afines': 'afines' in t, 'seguros': 'seguro' in t}
