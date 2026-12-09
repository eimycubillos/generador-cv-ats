"""Uso: python src/main.py [--umbral 78] [--fecha 2026-12-03]
Lee data/vacantes/*.txt, califica contra data/perfil_eimy.yaml, genera CV (>= umbral), reporte de brechas y seguimiento en Excel."""
import argparse, re, sys
from datetime import date
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
from diccionario import norm
from lector_vacante import leer_archivo, analizar
from calificador import calificar
from generar_cv import generar
from brechas import markdown, ruta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

R = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('--umbral', type=float, default=78); ap.add_argument('--fecha', default=str(date.today()))
a = ap.parse_args()
perfil = yaml.safe_load(open(R / 'data/perfil_eimy.yaml', encoding='utf-8'))
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', norm(s)).strip('_')

filas = []
for f in sorted((R / 'data/vacantes').glob('*.txt')):
    try: v = leer_archivo(f)
    except ValueError as e: print('OMITIDA:', e); continue
    req = analizar(v['texto']); res = calificar(req, perfil)
    carpeta = ''
    if res['total'] >= a.umbral:
        carpeta = f"{a.fecha}_{slug(v['empresa'])}_{slug(v['cargo'])}"
        generar(perfil, req, R / 'CVS_GENERADOS' / carpeta)
    filas.append((v, req, res, carpeta))

(R / 'reportes').mkdir(exist_ok=True)
sin = [(v, r) for v, q, r, c in filas if not c]
(R / 'reportes/reporte_brechas.md').write_text('# Vacantes sin CV: cómo llegar al umbral\n\n' + '\n'.join(markdown(v, r, a.umbral) for v, r in sin), encoding='utf-8')

wb = Workbook(); H = Font(bold=True, color='FFFFFF'); FILL = PatternFill('solid', fgColor='6D28D9')
def hoja(ws, cols):
    ws.append(cols)
    for c in ws[1]: c.font, c.fill = H, FILL
ws = wb.active; ws.title = 'Postulaciones'; hoja(ws, ['N°', 'Empresa', 'Cargo', 'Link', 'Salario', 'Puntaje', 'Fecha', 'Postulada', 'Carpeta CV', 'Notas'])
for i, (v, q, r, c) in enumerate([x for x in filas if x[3]], 1): ws.append([i, v['empresa'], v['cargo'], v['link'], int(v['salario'] or 0), r['total'], a.fecha, '☐', c, ''])
ws2 = wb.create_sheet('Todas las revisadas'); hoja(ws2, ['Empresa', 'Cargo', 'Link', 'Puntaje', 'Estado'])
for v, q, r, c in filas: ws2.append([v['empresa'], v['cargo'], v['link'], r['total'], 'CV generado' if c else 'Sin CV'])
ws3 = wb.create_sheet('Sin CV - cómo llegar'); hoja(ws3, ['Empresa', 'Cargo', 'Puntaje', '+Ruta rápida', '+Con estudio', 'Veredicto'])
for v, r in sin:
    cv, est, ver = ruta(r, a.umbral); ws3.append([v['empresa'], v['cargo'], r['total'], cv, est, ver])
for w in wb.worksheets:
    for col, ancho in zip('ABCDEFGHIJ', [24, 30, 36, 14, 14, 30, 12, 12, 40, 20]): w.column_dimensions[col].width = ancho
wb.save(R / 'seguimiento_postulaciones.xlsx')

print(f"{'Empresa':26}{'Cargo':32}{'Puntaje':>8}  Resultado")
for v, q, r, c in filas: print(f"{v['empresa']:26}{v['cargo']:32}{r['total']:>8}  {'CV generado → ' + c if c else 'sin CV'}")
