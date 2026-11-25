#!/usr/bin/env python3
"""Del listado de reels de un perfil (salida de reels_ig.mjs) a la tabla con vistas, el top N y las hojas de miniaturas.

Antes se hacia con Python suelto en cada analisis (Mateo e Inmenta, 30/09/26). Ahora queda en el kit.

uso: python3 perfil.py <reels_todos.json> <_analisis> [top=10] [--miniaturas]
  -> <_analisis>/reels_todos.csv   puesto, codigo, fecha, vistas, likes, comentarios, vs_mediana, url (lo lee pares.py)
     <_analisis>/top.txt           los codigos del top N, uno por linea (para el yt-dlp del paso 2)
     <_analisis>/perfil.txt        resumen: cuantos, mediana, por mes, top N con su multiplo de la mediana
  --miniaturas (con el python del venv, necesita PIL):
     <_analisis>/miniaturas/<codigo>.jpg y <_analisis>/miniaturas_hoja_NN.jpg (40 por hoja, por fecha;
     borde rojo = top N, amarillo = 10 veces la mediana o mas). Sirve para clasificar formatos de todo el perfil.
"""
import csv, datetime, json, statistics, sys, time, urllib.request
from collections import defaultdict
from pathlib import Path


def fecha_de_pk(pk):
    ms = (int(pk) >> 23) + 1314220021721
    return datetime.datetime.utcfromtimestamp(ms / 1000).date().isoformat()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__); sys.exit(1)
    src, A = Path(args[0]), Path(args[1])
    top_n = int(args[2]) if len(args) > 2 else 10
    A.mkdir(parents=True, exist_ok=True)
    d = json.loads(src.read_text())
    reels, vistos = [], set()
    for r in d["reels"] if isinstance(d, dict) else d:
        c = r.get("code")
        if not c or c in vistos:
            continue
        vistos.add(c)
        reels.append({"codigo": c, "fecha": fecha_de_pk(r["pk"]), "vistas": r.get("play_count") or 0,
                      "likes": r.get("like_count") or 0, "comentarios": r.get("comment_count") or 0,
                      "likes_ocultos": bool(r.get("like_and_view_counts_disabled")),
                      "fijado": bool(r.get("clips_tab_pinned_user_ids")),
                      "miniatura": r.get("display_uri", "")})
    if not reels:
        print("sin reels en", src); sys.exit(1)
    med = statistics.median(r["vistas"] for r in reels) or 1
    reels.sort(key=lambda r: -r["vistas"])
    for i, r in enumerate(reels, 1):
        r["puesto"], r["vs_mediana"] = i, round(r["vistas"] / med, 1)
        r["url"] = f"https://www.instagram.com/reel/{r['codigo']}/"
        # alcance contra captura: un "comentá X" infla los comentarios sin decir nada de la edicion
        r["com_100v"] = round(r["comentarios"] / r["vistas"] * 100, 2) if r["vistas"] else 0
    cols = ["puesto", "codigo", "fecha", "vistas", "likes", "comentarios", "vs_mediana", "com_100v", "likes_ocultos",
            "fijado", "url"]
    with open(A / "reels_todos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(reels)
    (A / "top.txt").write_text("\n".join(r["codigo"] for r in reels[:top_n]) + "\n")
    # los de abajo, de la misma epoca que el top (sin ellos "lo que separa" es opinion: Heras se hizo 8 contra 8)
    desde = min(r["fecha"] for r in reels[:top_n])
    misma_epoca = [r for r in reels[top_n:] if r["fecha"] >= desde and not r["fijado"]]
    abajo = sorted(misma_epoca, key=lambda r: r["vistas"])[:max(3, top_n // 2)]
    (A / "abajo.txt").write_text("\n".join(r["codigo"] for r in abajo) + "\n")

    por_mes = defaultdict(list)
    for r in reels:
        por_mes[r["fecha"][:7]].append(r["vistas"])
    L = [f"{len(reels)} reels, mediana {med:,.0f} vistas, del {min(r['fecha'] for r in reels)} al "
         f"{max(r['fecha'] for r in reels)}", "", "mes       reels  mediana     maximo"]
    for m in sorted(por_mes):
        v = por_mes[m]
        L.append(f"{m}   {len(v):5}  {statistics.median(v):9,.0f}  {max(v):9,.0f}")
    L += ["", f"top {top_n} (vs_mediana = cuantas veces la mediana del perfil)"]
    for r in reels[:top_n]:
        marcas = (" fijado" if r["fijado"] else "") + (" likes-ocultos" if r["likes_ocultos"] else "")
        L.append(f"{r['puesto']:3} {r['codigo']}  {r['fecha']}  {r['vistas']:>10,}  x{r['vs_mediana']}"
                 f"  {r['com_100v']} com/100v{marcas}")
    nf, nl = sum(r["fijado"] for r in reels), sum(r["likes_ocultos"] for r in reels)
    L += ["", f"abajo.txt: {len(abajo)} de los menos vistos desde {desde} (misma epoca que el top), para comparar"]
    L += ["", f"fijados: {nf}; con likes ocultos: {nl}. Antes de comparar vistas, separar fijados, re-subidas y los que "
              f"piden comentar (com/100v alto)."]
    (A / "perfil.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

    if "--miniaturas" in sys.argv:
        hojas(reels, A, top_n, med)


def hojas(reels, A, top_n, med):
    from PIL import Image, ImageDraw, ImageFont
    M = A / "miniaturas"; M.mkdir(exist_ok=True)
    for r in reels:
        p = M / f"{r['codigo']}.jpg"
        if p.exists() or not r["miniatura"]:
            continue
        try:
            urllib.request.urlretrieve(r["miniatura"], p); time.sleep(0.3)
        except Exception as e:
            print("sin miniatura", r["codigo"], e)
    try:
        fuente = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
    except Exception:
        fuente = ImageFont.load_default()
    orden = sorted(reels, key=lambda r: r["fecha"])
    W, H, COLS = 200, 356, 8
    for h, i in enumerate(range(0, len(orden), 40), 1):
        lote = orden[i:i + 40]
        filas = (len(lote) + COLS - 1) // COLS
        hoja = Image.new("RGB", (COLS * W, filas * (H + 40)), "white")
        dr = ImageDraw.Draw(hoja)
        for j, r in enumerate(lote):
            x, y = (j % COLS) * W, (j // COLS) * (H + 40)
            p = M / f"{r['codigo']}.jpg"
            if p.exists():
                im = Image.open(p).convert("RGB")
                im.thumbnail((W, H)); hoja.paste(im, (x + (W - im.width) // 2, y))
            color = "red" if r["puesto"] <= top_n else ("orange" if r["vistas"] >= 10 * med else None)
            if color:
                dr.rectangle([x + 1, y + 1, x + W - 2, y + H - 2], outline=color, width=5)
            dr.text((x + 4, y + H + 2), f"{r['codigo']} {r['fecha'][5:]}", fill="black", font=fuente)
            dr.text((x + 4, y + H + 20), f"{r['vistas']:,} (x{r['vs_mediana']})", fill="black", font=fuente)
        hoja.save(A / f"miniaturas_hoja_{h:02}.jpg", quality=85)
    print(f"hojas de miniaturas en {A}")


if __name__ == "__main__":
    main()
