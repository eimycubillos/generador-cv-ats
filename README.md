# 📄 Generador de CV adaptado a cada vacante (ATS)

## Problema
Adaptar manualmente el CV a cada vacante es lento, y no siempre es claro si vale la pena postularse. Se necesita calificar cada oferta contra el perfil, generar el CV solo cuando hay buena afinidad y saber **qué falta** cuando no la hay.

## Solución
1. **Lee la vacante** (texto pegado) y extrae herramientas, funciones, años de experiencia, carrera, inglés y habilidades blandas.
2. **La califica de 0 a 100** contra el perfil base:

| Criterio | Peso |
|---|---|
| Herramientas | 25 |
| Funciones | 25 |
| Experiencia | 15 |
| Formación | 12 |
| Idiomas | 8 |
| Habilidades blandas | 5 |
| Palabras clave ATS | 10 |

3. Si llega al **78 % o más**, genera un CV en PDF: reordena los logros (sin cambiar su texto), prioriza las competencias que pide la vacante y usa un título genérico por tipo de vacante.
4. Si no llega, escribe un **reporte de brechas** con cuántos puntos suma cada mejora y dos rutas: *rápida* (solo ajustar el CV) y *con estudio*.
5. Registra todo en un Excel de seguimiento (postulaciones, todas las revisadas y vacantes sin CV).

**Regla de honestidad:** el generador nunca inventa. Solo usa lo que está en `data/perfil_eimy.yaml`; lo que falta se reporta como brecha.

## Herramientas
Python · PyYAML · ReportLab (PDF) · openpyxl (Excel) · pytest.

## Cómo reproducirlo
```bash
pip install pyyaml reportlab openpyxl pytest pypdf
python src/main.py --umbral 78 --fecha 2026-12-09
pytest -q tests
```
Para probar con otra oferta, agrega un `.txt` en `data/vacantes/` con la cabecera `EMPRESA:`, `CARGO:`, `SALARIO:`, `LINK:` y el texto de la oferta debajo. Si `LINK` queda vacío, se toma la primera URL del texto. Las plantillas con menos de 20 palabras se omiten.

## Resultados (7 vacantes de ejemplo)
| Vacante | Puntaje | Resultado |
|---|---|---|
| Analista de Suscripción | 85,5 | ✅ CV generado |
| Analista de Datos de Seguros | 80,4 | ✅ CV generado |
| Analista de Cartera | 75,2 | 🟢 Sin CV: la ruta rápida (+6,5) la deja sobre el umbral |
| Analista BI | 74,9 | 🟢 Sin CV: la ruta rápida (+5,6) la deja sobre el umbral |
| Analista de Riesgos Operativos | 68,1 | 🟡 Sin CV: requiere estudio (+22,5 con estudio) |
| Científico de Datos Junior | 33,7 | 🔴 Sin CV: brecha estructural |
| Analista Supply Chain | 32,6 | 🔴 Sin CV: brecha de experiencia y formación |

Ejemplos en `docs/`: [CV generado](docs/ejemplo_CV_generado.pdf), [reporte de brechas](docs/ejemplo_reporte_brechas.md) y [Excel de seguimiento](docs/ejemplo_seguimiento_postulaciones.xlsx).

## Estructura
```
data/perfil_eimy.yaml   perfil base (única fuente de verdad)
data/vacantes/          ofertas de ejemplo en texto
src/                    lector_vacante · calificador · generar_cv · brechas · main
tests/                  8 pruebas
```

## Aprendizajes
Convertir un criterio de negocio (afinidad con una vacante) en un puntaje explicable y sumable, y diseñar una automatización que se niega a inventar datos.

## Para usarlo con tu propio perfil
Copia `data/perfil_eimy.yaml`, llénalo con tus datos y apunta `src/main.py` a ese archivo. Las vacantes de `data/vacantes/` son ofertas de ejemplo. **No subas tus postulaciones reales**: `CVS_GENERADOS/`, `reportes/` y `seguimiento_postulaciones.xlsx` ya están en `.gitignore`.
