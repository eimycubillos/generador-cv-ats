"""Genera el CV en PDF a partir del perfil base. Reglas: no inventa nada; los logros van literales y solo cambia su orden;
el título es genérico por tipo de vacante (nunca lleva el cargo ni la empresa)."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from diccionario import norm, DISPLAY

ss = getSampleStyleSheet()
H = ParagraphStyle('H', parent=ss['Heading2'], textColor=colors.HexColor('#6D28D9'), fontSize=11, spaceBefore=8, spaceAfter=3)
B = ParagraphStyle('B', parent=ss['BodyText'], fontSize=9.5, leading=13)


def ordenar_logros(logros, req):
    objetivo = set(req['herramientas']) | set(req['funciones']) | set(req['blandas'])
    return sorted(logros, key=lambda l: -len(set(l['tags']) & objetivo))   # estable: mantiene el orden original en empates


def competencias(p, req):
    objetivo = set(req['herramientas']) | set(req['funciones'])
    todas = list(p['herramientas']) + list(p['funciones'])
    return sorted(todas, key=lambda c: (c not in objetivo,))   # primero lo que pide la vacante; solo lo respaldado por el perfil


def generar(p, req, destino: Path):
    destino.mkdir(parents=True, exist_ok=True)
    tipo = req['tipo']; c = p['contacto']
    s = [Paragraph(f"<b>{p['nombre']}</b>", ParagraphStyle('N', parent=ss['Title'], fontSize=20, alignment=0, textColor=colors.HexColor('#6D28D9'))),
         Paragraph(p['titulos'][tipo], ParagraphStyle('T', parent=B, fontSize=12, textColor=colors.HexColor('#555555'))),
         Paragraph(f"{c['correo']} · {c['ciudad']}<br/>{c['linkedin']} · {c['github']}", B), HRFlowable(width='100%', color=colors.HexColor('#6D28D9')),
         Paragraph('Perfil', H), Paragraph(p['perfiles'][tipo], B), Paragraph('Competencias clave', H),
         Paragraph(' · '.join(DISPLAY.get(x, x.capitalize()) for x in competencias(p, req)), B), Paragraph('Experiencia', H)]
    for e in p['experiencia']:
        s.append(Paragraph(f"<b>{e['cargo']}</b> — {e['empresa']} ({e['inicio']} a {e['fin']})", B))
        for l in ordenar_logros(e['logros'], req): s.append(Paragraph('• ' + l['texto'], B))
        s.append(Spacer(1, 4))
    ed = p['educacion']
    s += [Paragraph('Educación', H), Paragraph(f"{ed['titulo']} — {ed['institucion']}" + (f" ({ed['anio']})" if ed.get('anio') else ''), B), Paragraph('Idiomas', H),
          Paragraph(f"Español: {p['idiomas']['espanol']} · Inglés: {p['idiomas']['ingles']}", B)]
    out = destino / 'CV_Eimy_Cubillos.pdf'
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=1.8*cm, bottomMargin=1.5*cm, title='CV Eimy Cubillos').build(s)
    return out
