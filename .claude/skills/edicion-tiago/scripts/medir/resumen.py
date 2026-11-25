#!/usr/bin/env python3
"""Resume <nombre>_cuadros.csv (de saltos.py): numeros por video en px/s y %/s (para comparar 24 con 30 cps)
y la lista de saltos de la v2. Uso: python resumen.py avance4 t05b t08 t02 > resumen.txt"""
import csv, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
FPS = {"avance4": 24}
TRAMO = lambda i: "gancho" if i < 204 else ("panel" if i < 357 else "tecnica")


def cargar(n):
    r = list(csv.DictReader(open(AQUI / f"{n}_cuadros.csv")))
    num = lambda k: np.array([float(x[k]) if x[k] != "" else np.nan for x in r])
    return {k: num(k) for k in r[0]}


def rachas(m):
    best = cur = 0
    for x in m:
        cur = cur + 1 if x else 0; best = max(best, cur)
    return best


eventos = {}
for n in sys.argv[1:]:
    d = cargar(n); fps = FPS.get(n, 30); N = len(d["i"])
    corte = d["corte"] > 0
    cerca = corte | np.roll(corte, 1) | np.roll(corte, -1)
    zs = np.abs(d["zoom"]) * fps                         # %/s
    ps = np.hypot(d["pan_x"], d["pan_y"]) * fps          # px/s
    ok = ~cerca & (d["inl"] > 0.3)
    quieta = ok & (zs < 0.6) & (ps < 6)
    acc_z = np.abs(np.diff(d["zoom"])) * fps * fps       # %/s^2
    acc_p = np.hypot(np.diff(d["pan_x"]), np.diff(d["pan_y"])) * fps * fps
    ok2 = ok[1:] & ok[:-1]
    obj = d["obj_p99"] * fps                             # px/s
    rap = (d["area_rap"] > 0.3) & ~cerca
    raz = d["razon_desenf"]
    pop = (d["area_pop"] > 1.0) & ~cerca
    # salto: cambio no explicado grande en 1-2 cuadros (los vecinos casi sin cambio)
    vec = lambda k: np.roll(d["area_pop"], k)
    pop_golpe = pop & ((vec(2) < 0.4) | (vec(-2) < 0.4))
    # frenada seca: objeto a > 600 px/s y al cuadro siguiente < 60 px/s
    fren = np.zeros(N, bool); arr = np.zeros(N, bool)
    fren[:-1] = (obj[:-1] > 600) & (obj[1:] < 60) & ~cerca[:-1] & ~cerca[1:] & (d["area_rap"][:-1] > 0.2)
    arr[1:] = (obj[1:] > 600) & (obj[:-1] < 60) & ~cerca[1:] & ~cerca[:-1] & (d["area_rap"][1:] > 0.2)
    ic = np.where(corte)[0]
    # corte tapado: camara rapida (> 15 %/s o > 300 px/s) o desenfoque de movimiento en los 2 cuadros de cada lado
    tap = []
    for c in ic:
        v = [k for k in (c - 2, c - 1, c + 1, c + 2) if 0 <= k < N]
        tap.append(any(zs[k] > 15 or ps[k] > 300 or (raz[k] == raz[k] and raz[k] < 0.7) for k in v))
    dur = N / fps
    print(f"== {n} ({fps} cps, {dur:.1f} s)")
    print(f"cortes/min {len(ic) / dur * 60:.1f}  tapados {100 * np.mean(tap) if tap else 0:.0f} %  (n={len(ic)})")
    print(f"camara: zoom mediana {np.median(zs[ok]):.2f} %/s  paneo mediana {np.median(ps[ok]):.0f} px/s  "
          f"quieta {100 * quieta[ok].mean():.0f} % de los cuadros  racha quieta max {rachas(quieta) / fps:.2f} s")
    print(f"aceleracion camara p50/p95/p99: zoom {np.percentile(acc_z[ok2], 50):.0f}/{np.percentile(acc_z[ok2], 95):.0f}/"
          f"{np.percentile(acc_z[ok2], 99):.0f} %/s2  paneo {np.percentile(acc_p[ok2], 50):.0f}/{np.percentile(acc_p[ok2], 95):.0f}/"
          f"{np.percentile(acc_p[ok2], 99):.0f} px/s2")
    vueltas = 0; ult = 0
    for k in range(N):
        if not ok[k]: ult = 0; continue
        s = np.sign(d["zoom"][k]) if zs[k] > 1.2 else 0
        if s and ult and s != ult: vueltas += 1
        if s: ult = s
    print(f"vueltas de zoom {vueltas / dur:.2f}/s")
    print(f"objetos: p99 velocidad mediana (cuadros con movimiento propio) {np.median(obj[ok & (d['area_mov'] > 0.5)]):.0f} px/s; "
          f"cuadros con algo a > 40 px/cuadro: {100 * rap.mean():.0f} %; de esos con desenfoque (razon < 0,7): "
          f"{100 * np.nanmean(raz[rap] < 0.7) if rap.any() else 0:.0f} %  razon mediana {np.nanmedian(raz[rap]) if rap.any() else 0:.2f}")
    print(f"aparece/desaparece (>1 % sin explicar): {pop.sum() / dur * 60:.0f}/min; de golpe (1-2 cuadros) {pop_golpe.sum() / dur * 60:.0f}/min; "
          f"area mediana {np.median(d['area_pop'][pop]) if pop.any() else 0:.1f} %")
    print(f"arranques secos {arr.sum() / dur * 60:.1f}/min  frenadas secas {fren.sum() / dur * 60:.1f}/min")
    eventos[n] = dict(d=d, fps=fps, corte=corte, tap=dict(zip(ic, tap)), pop_golpe=pop_golpe, fren=fren, arr=arr, rap=rap,
                      raz=raz, acc_z=acc_z, acc_p=acc_p, ok2=ok2, quieta=quieta)

# lista de saltos de la v2, con umbrales sacados de Tiago (p99 de los 3 videos)
if "avance4" in eventos:
    T = [eventos[k] for k in eventos if k != "avance4"]
    uz = np.percentile(np.concatenate([t["acc_z"][t["ok2"]] for t in T]), 99)
    up = np.percentile(np.concatenate([t["acc_p"][t["ok2"]] for t in T]), 99)
    e = eventos["avance4"]; d = e["d"]; N = len(d["i"])
    print(f"\n== saltos de avance4 (cuadro = el que llega; aceleracion de camara contra el p99 de Tiago: zoom {uz:.0f} %/s2, paneo {up:.0f} px/s2)")
    lista = []
    for k in range(N):
        why = []
        if e["corte"][k] and not e["tap"].get(k, True): why.append("corte sin tapar")
        if e["pop_golpe"][k]: why.append(f"aparece/desaparece de golpe {d['area_pop'][k]:.1f} % (graf {d['pct_graf'][k]:.0f} %, y {d['y_zona'][k]:.2f})")
        if e["rap"][k] and not (e["raz"][k] < 0.7): why.append(f"rapido sin desenfoque {d['obj_p99'][k]:.0f} px/cuadro area {d['area_rap'][k]:.1f} % (razon {e['raz'][k]:.2f}, graf {d['pct_graf'][k]:.0f} %)")
        if e["fren"][k]: why.append(f"frenada seca ({d['obj_p99'][k]:.0f} -> {d['obj_p99'][k + 1]:.0f} px/cuadro)")
        if e["arr"][k]: why.append(f"arranque seco ({d['obj_p99'][k - 1]:.0f} -> {d['obj_p99'][k]:.0f} px/cuadro)")
        if k >= 1 and e["ok2"][k - 1] and (e["acc_z"][k - 1] > uz or e["acc_p"][k - 1] > up):
            why.append(f"camara de golpe (zoom {d['zoom'][k - 1]:+.2f} -> {d['zoom'][k]:+.2f} %/cuadro, paneo {d['pan_x'][k - 1]:+.0f} -> {d['pan_x'][k]:+.0f} px)")
        if why:
            lista.append((int(d["i"][k]), why))
    for i, w in lista:
        print(f"{i:4d} {i / 24:6.2f}s {TRAMO(i):8s} " + " | ".join(w))
    q = e["quieta"]; ini = None
    print("\nrachas de camara quieta >= 0,5 s:")
    for k in range(N + 1):
        if k < N and q[k]:
            ini = k if ini is None else ini
        elif ini is not None:
            if k - ini >= 12: print(f"  {ini}-{k - 1} ({(k - ini) / 24:.2f} s) {TRAMO(ini)}")
            ini = None
