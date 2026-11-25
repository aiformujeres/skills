# Palabras grandes por video: agrupa los textos OCR grandes (>=85 px, no la marca) en apariciones
import json, sys, os, statistics as st
M = os.path.expanduser("~/Claude-bases/2026-10-23 analisis edicion Cachetada/_analisis/medidas")
VIDS = sys.argv[1:]
for v in VIDS:
    p = f"{M}/{v}/textos.json"
    if not os.path.exists(p): print(v, "sin textos"); continue
    T = [x for x in json.load(open(p)) if x["alto_px_1920"] >= 85 and "CACHETADA" not in x["texto"].upper()
         and x["t_out"] - x["t_in"] < 8]
    T.sort(key=lambda x: x["t_in"])
    grupos = []
    for x in T:
        if grupos and x["t_in"] <= grupos[-1]["fin"] + 0.05:
            g = grupos[-1]; g["items"].append(x); g["fin"] = max(g["fin"], x["t_out"])
        else:
            grupos.append({"ini": x["t_in"], "fin": x["t_out"], "items": [x]})
    dur = json.load(open(f"{M}/{v}/medidas.json")).get("duracion_s") if os.path.exists(f"{M}/{v}/medidas.json") else None
    lin, may, minu, yc, xl, h, rep = [], 0, 0, [], [], [], 0
    for g in grupos:
        # líneas a la vez: máximo de cajas que se pisan en el tiempo con distinto y
        ys = sorted({round(i["caja"][1] / 60) for i in g["items"]})
        lin.append(len(ys))
        txt = " ".join(i["texto"] for i in g["items"])
        letras = [c for c in txt if c.isalpha()]
        if letras and sum(c.isupper() for c in letras) / len(letras) > 0.7: may += 1
        else: minu += 1
        for i in g["items"]:
            yc.append((i["caja"][1] + i["caja"][3]) / 2); xl.append(i["caja"][0]); h.append(i["alto_px_1920"])
        if len(ys) == 1 and len(g["items"]) >= 3: rep += 1
    n = len(grupos)
    print(f"{v}: {n} apariciones" + (f" ({n/dur*60:.1f}/min)" if dur else ""),
          f"| líneas a la vez: 1={lin.count(1)} 2={lin.count(2)} 3+={sum(1 for l in lin if l>=3)}",
          f"| MAYÚS {may} / minús {minu}",
          f"| palabra x palabra en el mismo lugar: {rep}",
          f"| y centro med {st.median(yc):.0f} ({min(yc):.0f}-{max(yc):.0f})" if yc else "",
          f"| x izq med {st.median(xl):.0f}" if xl else "", f"| alto med {st.median(h):.0f}" if h else "")
    print("   ", " · ".join("/".join(i["texto"] for i in g["items"])[:40] for g in grupos[:14]))
