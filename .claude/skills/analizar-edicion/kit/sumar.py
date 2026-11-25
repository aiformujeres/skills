#!/usr/bin/env python3
"""Suma los JSON de por_video/ (vocabulario del BRIEF.md) para la síntesis.

Uso:  python sumar.py <_analisis>      Deja <_analisis>/suma.txt y lo imprime.
Cuenta en cuántos videos aparece cada recurso (estilo fijo = aparece en casi todos), y cómo se reparte por origen
(guion / rodaje / edición / IA), por herramienta y por si aplica a anuncios.
"""
import collections, glob, io, json, statistics as st, sys
from pathlib import Path

an = Path(sys.argv[1])
out = io.StringIO()
p = lambda *a: print(*a, file=out)

V = []
for f in sorted(glob.glob(str(an / "por_video/*.json"))):
    try:
        V.append(json.load(open(f)))
    except Exception as e:
        p("ERROR", f, e)
n = len(V)
p(f"{n} videos\n\n== ficha")
for v in V:
    r = v.get("ritmo", {})
    p(f"{v['video']:24} {v.get('dur', 0):5.1f}s  {v.get('likes', 0):>6} likes  cvm={r.get('cambios_visuales_por_min')} "
      f"maxsin={r.get('seg_max_sin_cambio')} cortes/min={r.get('cortes_camara_por_min')} plano={r.get('plano_mediano_s')} "
      f"| {v.get('presentador', '')[:20]} | {v.get('formato', '')[:50]}")

ev = [(v["video"], e) for v in V for e in v.get("eventos", [])]
p(f"\n== eventos: {len(ev)}")
p("capa", collections.Counter(e.get("capa", "") for _, e in ev).most_common())

p(f"\n== capa/tipo: veces y en cuántos de {n} videos (estilo fijo = {n - 1} o más)")
ct = collections.Counter((e.get("capa", ""), e.get("tipo", "")) for _, e in ev)
vid = collections.defaultdict(set)
for nombre, e in ev:
    vid[(e.get("capa", ""), e.get("tipo", ""))].add(nombre)
for k, c in sorted(ct.items(), key=lambda x: (-len(vid[x[0]]), -x[1])):
    marca = "  ← fijo" if len(vid[k]) >= n - 1 else ""
    p(f"{c:4} en {len(vid[k])} videos  {k[0]}/{k[1]}{marca}")

for campo in ("funcion", "origen", "con_que", "anuncio"):
    p(f"\n== {campo}")
    p(collections.Counter(e.get(campo, "") for _, e in ev).most_common())

p("\n== con_que por capa (qué herramienta pide cada cosa)")
cq = collections.defaultdict(collections.Counter)
for _, e in ev:
    cq[e.get("capa", "")][e.get("con_que", "")] += 1
for k, c in sorted(cq.items(), key=lambda x: -sum(x[1].values())):
    p(f"{k:12} {c.most_common(5)}")

p("\n== lo que NO aplica o hay que adaptar para anuncios")
for nombre, e in ev:
    if e.get("anuncio") in ("no_aplica", "adaptar"):
        p(f"{nombre[9:]:12} {e.get('t0', 0):5.1f}s {e.get('anuncio'):9} {e.get('capa')}/{e.get('tipo')}: {str(e.get('detalle', ''))[:90]}")

p("\n== desfase evento vs palabra (cuadros)")
d = [e["desfase_cuadros"] for _, e in ev if isinstance(e.get("desfase_cuadros"), (int, float))]
if d:
    d.sort()
    p(f"n {len(d)} · mediana {st.median(d)} · p25 {d[len(d) // 4]} · p75 {d[3 * len(d) // 4]}")

p("\n== cuadros de animación por capa/tipo (mediana)")
ca = collections.defaultdict(list)
for _, e in ev:
    x = e.get("cuadros_anim")
    if isinstance(x, (int, float)) and x > 0:
        ca[e.get("capa", "") + "/" + e.get("tipo", "")].append(x)
for k, x in sorted(ca.items(), key=lambda t: -len(t[1]))[:30]:
    p(f"{k:40} n={len(x):3} mediana={st.median(x)}")

p("\n== efecto de sonido pegado a cada capa")
sc = collections.defaultdict(collections.Counter)
for _, e in ev:
    if e.get("capa") not in ("sfx", "musica"):
        s = e.get("sfx")
        sc[e.get("capa", "")]["con sfx" if s else "sin sfx"] += 1
for k, c in sorted(sc.items()):
    p(f"{k:12} {dict(c)}")

p("\n== estilos de texto")
tx = [(v["video"], t) for v in V for t in v.get("textos", [])]
for nombre, t in tx:
    p(f"{nombre[9:]:12} {t.get('estilo', '')[:24]:24} {t.get('fuente', '')[:22]:22} {t.get('color', '')[:18]:18} "
      f"{str(t.get('alto_px', '')):>5}px detrás={t.get('detras_de_persona')} {t.get('trayectoria', '')[:30]:30} → {t.get('que_palabra', '')[:50]}")

p("\n== música")
for v in V:
    m = v.get("musica", {})
    p(f"{v['video'][9:]:12} {m.get('bajo_voz_lu')} LU bajo la voz, bpm {m.get('bpm')}, {m.get('caracter', '')[:60]}, huecos {m.get('huecos')}")

p("\n== reglas (todas)")
for v in V:
    for r in v.get("reglas", []):
        p(f"{v['video'][9:]:12} {r}")

txt = out.getvalue()
(an / "suma.txt").write_text(txt)
print(txt)
