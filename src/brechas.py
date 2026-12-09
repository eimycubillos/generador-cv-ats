"""Reporte de brechas: cuántos puntos suma cada mejora y qué ruta conviene (rápida = solo CV, con estudio = más puntos)."""

def ruta(res, umbral):
    cv = sum(f[2] for f in res['faltantes'] if f[3] == 'cv')
    est = sum(f[2] for f in res['faltantes'] if f[3] == 'estudio')
    t = res['total']; estruct = sum(f[2] for f in res['faltantes'] if f[3] == 'estructural')
    veredicto = 'verde (alcanza solo con el CV)' if t + cv >= umbral else 'amarillo (requiere estudio)' if t + cv + est >= umbral else 'rojo (difícil: brecha estructural)'
    if estruct > 10 and not veredicto.startswith('verde'): veredicto = 'rojo (difícil: faltan experiencia o formación)'
    return round(cv, 1), round(est, 1), veredicto


def markdown(v, res, umbral):
    cv, est, ver = ruta(res, umbral)
    L = [f"## {v['empresa']} — {v['cargo']}  ({res['total']}%)", f"Veredicto: **{ver}** · ruta rápida +{cv} pts · con estudio +{est} pts", '']
    nombres = {'cv': 'Agregar al CV (solo si es real)', 'estudio': 'Estudiar / practicar', 'estructural': 'Estructural (experiencia o formación)'}
    for clase in ('cv', 'estudio', 'estructural'):
        items = [f for f in res['faltantes'] if f[3] == clase]
        if items:
            L.append(f'**{nombres[clase]}**')
            L += [f'- {f[0]}: {f[1]} → +{f[2]:.1f} pts' for f in items[:8]]
            L.append('')
    return '\n'.join(L)
