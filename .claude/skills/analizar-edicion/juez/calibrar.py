#!/usr/bin/env python3
"""Calibra el juez contra las notas viejas de Leandro, a ciegas.

  $P calibrar.py preparar <casos.json> <dir_hojas>   arma una carpeta ciega por caso (c01, c02...) con hojas_juez.py
                                                    y guarda el mapa en <dir_hojas>/../datos/mapa_ciego.json
  $P calibrar.py comparar <dir_hojas>               lee cada juicio.json y compara con la nota de Leandro:
                                                    error medio, sesgo, % a 1 punto o menos, orden dentro de cada serie
Los casos con confianza "baja" o sin video se saltean.
"""
import json, re, subprocess, sys
from pathlib import Path

J = Path(__file__).resolve().parent
P = str(Path.home() / ".local/share/demucs-venv/bin/python")


def tramo(t):
    """'entero' -> None; 'primeros 11 s' -> (0, 11); '12-30' o '12 a 30' -> (12, 30). '4,7 s' es un numero, no un tramo."""
    if not t or "entero" in t:
        return None
    m = re.search(r"primeros?\s+([\d.,]+)", t)
    if m:
        return (0.0, float(m.group(1).replace(",", ".")))
    m = re.search(r"([\d.]+)\s*(?:-|\ba\b|\bal\b)\s*([\d.]+)", t)
    if m:
        return (float(m.group(1)), float(m.group(2)))
    return None


def preparar(casos_p, dir_h):
    casos = [c for c in json.load(open(casos_p)) if c.get("existe") and c.get("confianza") != "baja"
             and c.get("nota") is not None and c.get("referencias")]
    dir_h = Path(dir_h); dir_h.mkdir(parents=True, exist_ok=True)
    mapa_p = dir_h.parent / "datos" / "mapa_ciego.json"
    mapa = json.load(open(mapa_p)) if mapa_p.exists() else {}
    hechos = {v["id"]: k for k, v in mapa.items()}
    n = len(mapa)
    for c in casos:
        if c["id"] in hechos:
            continue
        n += 1; k = f"c{n:02d}"
        cmd = [P, str(J / "hojas_juez.py"), c["video"], str(dir_h / k)] + c["referencias"][:4]
        tr = tramo(c.get("tramo", ""))
        if tr:
            cmd += ["--tramo", f"{tr[0]},{tr[1]}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print("FALLO", c["id"], r.stderr[-300:]); n -= 1; continue
        mapa[k] = {"id": c["id"], "creador": c["creador"], "nota": c["nota"], "serie": c.get("serie"),
                   "orden_en_serie": c.get("orden_en_serie"), "nota_fuente": c.get("nota_fuente")}
        json.dump(mapa, open(mapa_p, "w"), indent=1, ensure_ascii=False)
        print(k, c["id"], "listo")
    print(len(mapa), "casos ciegos en", dir_h)


def comparar(dir_h):
    dir_h = Path(dir_h)
    mapa = json.load(open(dir_h.parent / "datos" / "mapa_ciego.json"))
    filas = []
    for k, m in sorted(mapa.items()):
        f = dir_h / k / "juicio.json"
        if not f.exists():
            continue
        try:
            nj = float(json.load(open(f))["nota"])
        except Exception:
            continue
        filas.append((k, m, nj, nj - float(m["nota"])))
    if not filas:
        sys.exit("todavia no hay juicios")
    err = sum(abs(d) for *_, d in filas) / len(filas)
    ses = sum(d for *_, d in filas) / len(filas)
    cerca = sum(abs(d) <= 1 for *_, d in filas) / len(filas)
    lit = [f for f in filas if f[1].get("nota_fuente") == "literal"]
    # orden dentro de cada serie: de a pares con notas distintas de Leandro
    ok = tot = 0
    series = {}
    for k, m, nj, d in filas:
        if m.get("serie"):
            series.setdefault(m["serie"], []).append((float(m["nota"]), nj))
    for s in series.values():
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                if s[i][0] != s[j][0]:
                    tot += 1
                    ok += (s[i][0] - s[j][0]) * (s[i][1] - s[j][1]) > 0
    print(f"casos {len(filas)} | error medio {err:.2f} | sesgo {ses:+.2f} | a 1 punto o menos {cerca:.0%}")
    if lit:
        print(f"solo notas literales ({len(lit)}): error medio {sum(abs(f[3]) for f in lit) / len(lit):.2f}")
    if tot:
        print(f"orden dentro de las series: {ok} de {tot} pares bien ({ok / tot:.0%})")
    print("\ncaso | id | Leandro | juez | diferencia")
    for k, m, nj, d in sorted(filas, key=lambda f: -abs(f[3])):
        print(f"{k} | {m['id']} | {m['nota']} | {nj} | {d:+.1f}")
    out = {"casos": len(filas), "error_medio": round(err, 2), "sesgo": round(ses, 2), "a_1_punto": round(cerca, 2),
           "pares_bien": ok, "pares": tot}
    json.dump(out, open(dir_h.parent / "datos" / "calibracion.json", "w"), indent=1)


if __name__ == "__main__":
    {"preparar": lambda: preparar(sys.argv[2], sys.argv[3]), "comparar": lambda: comparar(sys.argv[2])}[sys.argv[1]]()
