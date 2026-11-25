#!/usr/bin/env python3
"""Los numeros de un analisis, sacados de lo que ya midio el kit, y el banco de numeros de todos los creadores.

Es la memoria de la skill: cada analisis suma una fila al banco y el proximo se compara contra todos los anteriores.
Tambien es la tarjeta de control: nuestro render se mide igual y se compara contra la fila del creador.

uso:
  python3 numeros.py <raiz>                       tabla por video + mediana (deja <raiz>/_analisis/numeros.csv)
  python3 numeros.py <raiz> --guardar "<creador>" ademas suma (o reemplaza) la fila del creador en el banco
  python3 numeros.py <raiz> --comparar "<creador>" nuestro render contra el rango del creador (tarjeta de control)
  python3 numeros.py <raiz> --comparar "<creador>" --videos <stem1,stem2>
                                                  contra los videos del formato que copiamos, no contra todo el creador
  python3 numeros.py <raiz> --separa              que medidas separan a los mas vistos (Spearman y tercios)
  python3 numeros.py --banco                      el banco entero con el rango de cada columna
Con --comparar, ademas (03/10/26, informe de errores frecuentes):
  --anterior <carpeta vN-1>   columna "version anterior": cada arreglo pasa por la tarjeta entera y se marca lo que empeoro
  --efectos <archivo>         la lista de efectos del codigo de la mezcla (json [[t, "archivo", db], ...], {"efectos": [...]}
                              o lineas "t tipo"): por tipo, repetidos, distancia y efectos sin corte cerca
  --crudo <crudo.json>        textos del fondo del crudo (kit/crudo.py) que no cuentan como texto de la edicion; si no se
                              pasa, se usa <control>/crudo.json o <raiz>/crudo.json si existe
  al final, el bloque POR EVENTO (lo que el promedio no ve) y un aviso si falta control/CONTROL.md.
Una version por carpeta de control (control/v2/videos/): con dos videos adentro compara la mediana de los dos.
Se mide el archivo que se entrega (normalizado), no el render crudo.
Correr con el python del venv (~/.local/share/demucs-venv/bin/python): el color necesita numpy; sin numpy esas
columnas quedan vacias. <raiz> es la carpeta del analisis (o la de un control con videos/ y _analisis/medidas/ medidos con medir_todo.sh).
"""
import csv, datetime, difflib, json, math, re, statistics, subprocess, sys
from pathlib import Path

BANCO = Path(__file__).resolve().parent.parent / "aprendizaje" / "numeros.csv"
PREF = Path(__file__).resolve().parent.parent / "aprendizaje" / "preferencias.json"
COLS = [  # (columna, que es) en el orden en que se muestran
    ("dur_s", "duracion"),
    ("palabras_s", "palabras por segundo"),
    ("pausas350_min", "pausas de 350 ms o mas por minuto (en la voz separada)"),
    ("voz_lufs", "voz en LUFS"),
    ("musica_bajo_voz_lu", "musica y efectos por debajo de la voz, en LU"),
    ("cortes_min", "cortes o cambios de imagen por minuto"),
    ("seg_sin_corte", "mediana de segundos entre cortes"),
    ("cara_pct", "alto de la cara en % del cuadro (mediana, cuando hay cara)"),
    ("cara_y_pct", "centro de la cara en % del alto (0 arriba)"),
    ("con_cara_pct", "% del tiempo con cara detectada"),
    ("movimiento", "movimiento mediano entre cuadros"),
    ("brillo", "brillo medio (0 a 1)"),
    ("contraste", "contraste (desvio de la luma)"),
    ("saturacion", "saturacion media en %"),
    ("temperatura_rb", "R menos B: + calido, - frio"),
    ("subtitulo_px", "alto mediano del subtitulo en px (OCR)"),
    ("letra_max_px", "letra mas grande en px (OCR)"),
    ("textos_a_la_vez", "textos en pantalla a la vez (promedio)"),
    ("texto_area_pct", "% del cuadro tapado por texto (mediana)"),
    ("texto_fuera_zona_pct", "% de textos fuera de la zona segura de Reels"),
    ("texto_dice_otra_pct", "% de textos que no repiten la voz"),
    ("sfx_min", "efectos por minuto (el detector tambien cuenta golpes de la musica: inflado)"),
    ("sfx_en_corte_min", "efectos por minuto que caen a 0,1 s o menos de un corte (los mas probables de ser reales)"),
    ("plano_max_s", "plano mas largo en s"),
    ("planos_8s_pct", "% del tiempo en planos de 8 s o mas (Heras: 42 % los que pegan, 71 % los flojos)"),
    ("salto_corte", "cuanto cambia el tamano de la cara en un corte (mediana, x veces; regla: 1,3 o mas)"),
    ("zoom_plano_pct_s", "cuanto crece o achica la cara dentro de un plano, % por segundo (mediana)"),
    ("texto_sobre_cara_pct", "% de textos sobre la cara (OCR contra la caja de la cara)"),
    ("silencio_muerto_min", "huecos de 0,2 s o mas sin voz ni musica, por minuto (regla: 0)"),
    ("musica_hook_lu", "cuanto mas baja que la voz esta la musica en 0-3 s (alto = hook sin musica)"),
    ("musica_hablando_db", "voz menos musica+efectos solo mientras habla (mediana en ventanas de 0,1 s; robusta a golpes)"),
    ("total_lufs", "mezcla final en LUFS (regla: -14)"),
    ("brillo_final", "brillo del ultimo segundo (0 = termina en negro)"),
]


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


def leer(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return {}


def color(video):
    """brillo, contraste, saturacion y R-B a 2 cuadros por segundo (de la tarjeta de control de Mateo, 02/10/26)."""
    try:
        import numpy as np
        a = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-vf", "fps=2,scale=216:384",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        x = np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.uint8)
        x = x.reshape(-1, 384, 216, 3).astype(np.float32)
        mx, mn = x.max(-1), x.min(-1)
        L = x @ np.array([0.299, 0.587, 0.114], np.float32)
        return {"brillo": round(float(L.mean()) / 255, 2), "contraste": round(float(L.std(axis=(1, 2)).mean()), 1),
                "saturacion": round(float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean()) * 100, 1),
                "temperatura_rb": round(float((x[..., 0] - x[..., 2]).mean()), 1)}
    except Exception:
        return {}


ZONA = (65, 270, 1015, 1248)  # Reels en 1080x1920
TOL_ZONA = 20  # el OCR mide la caja con sombra y descendentes: la v4 aprobada del 06 pasaba y 1248 por 2-18 px


def textos_en_pantalla(tx, dur, W, H):
    """Todo en px de como se ve en un Reel de 1080x1920: un video chico se agranda y uno horizontal va al medio con
    barras. Antes del 02/10/26 los 720x1280 y los horizontales daban la letra en otra escala y la zona sin calcular."""
    pasos = [i * 0.25 for i in range(int(dur / 0.25))]
    if not tx or not pasos:
        return {}
    k = min(1080 / W, 1920 / H)
    ox, oy = (1080 - W * k) / 2, (1920 - H * k) / 2
    vivos = lambda s: [t for t in tx if t["t_in"] <= s < t["t_out"]]
    area = lambda s: sum((t["caja"][2] - t["caja"][0]) * (t["caja"][3] - t["caja"][1]) for t in vivos(s)) / (W * H)
    altos = [t["alto_px"] * k for t in tx if t.get("alto_px", 0) > 0]
    subs = [t["alto_px"] * k for t in tx if t.get("que_es") == "subtitulo" and t.get("alto_px", 0) > 0]
    def fuera(t):
        x0, y0, x1, y1 = (t["caja"][0] * k + ox, t["caja"][1] * k + oy, t["caja"][2] * k + ox, t["caja"][3] * k + oy)
        T = TOL_ZONA
        return not (x0 >= ZONA[0] - T and y0 >= ZONA[1] - T and x1 <= ZONA[2] + T and y1 <= ZONA[3] + T)
    return {"textos_a_la_vez": round(statistics.mean(len(vivos(s)) for s in pasos), 2),
            "texto_area_pct": round(statistics.median(area(s) for s in pasos) * 100, 1),
            "letra_max_px": round(max(altos)) if altos else None,
            "subtitulo_px": round(statistics.median(subs)) if subs else None,
            "texto_fuera_zona_pct": round(sum(map(fuera, tx)) / len(tx) * 100),
            "vertical": H > W}


def tapa_cara(t, con, W, H):
    """El texto tapa la cara: caja del texto contra la caja de la cara en ese momento (ancho de cara ~0,8 del alto).
    El "sobre la cara" de medidas_nuevas.py solo mira la altura y cuenta tambien el texto al costado de la cabeza."""
    if not con:
        return False
    mid = (t["t_in"] + t["t_out"]) / 2
    c = min(con, key=lambda c: abs(c[0] - mid))
    if abs(c[0] - mid) > 0.5:
        return False
    _, x, y, h = c
    fh = h * H; fw = 0.8 * fh; cx, cy = x * W, y * H
    x0, y0, x1, y1 = t["caja"]
    if y1 - y0 > 450:          # caja que el OCR junto de varias lineas en el tiempo: no sirve
        return False
    return x0 < cx + fw / 2 and x1 > cx - fw / 2 and y0 < cy + fh / 2 and y1 > cy - fh / 2


# ------------------------------------------------------------------ OCR sin el fondo (03/10/26)
def norm_txt(s):
    return re.sub(r"[^a-z0-9áéíóúñü%$]+", " ", s.lower()).strip()


def fondo_de(raiz, ruta=None):
    """Tokens de los textos que el OCR lee en el crudo (kit/crudo.py): cuadro, tapa de libro, remera. Manu 03/10: el
    cuadro "KEITH HARING" y la tapa del libro dieron letra de 322 px y 43 % fuera de zona."""
    r = Path(raiz).resolve()
    cands = [Path(ruta)] if ruta else [r / "crudo.json", r.parent / "crudo.json"]
    for c in cands:
        d = leer(c)
        if d.get("textos_fondo") is not None:
            toks = {x for f in d["textos_fondo"] for x in norm_txt(f["texto"]).split() if len(x) >= 3}
            return toks, c
    return set(), None


def parecido(tok, fondo):
    for f in fondo:
        if tok == f or (min(len(tok), len(f)) >= 4 and (tok in f or f in tok)):
            return True
        if difflib.SequenceMatcher(None, tok, f).ratio() >= 0.75:
            return True
    return False


def en_crudo(t, fondo):
    toks = [x for x in norm_txt(t.get("texto", "")).split() if len(x) >= 3]
    return bool(toks) and sum(parecido(x, fondo) for x in toks) / len(toks) >= 0.6


def banda_subs(tx, fondo):
    """Tamano y altura de los subtitulos de verdad (los que no se parecen al crudo): (alto min, alto max, y min, y max)."""
    ss = [x for x in tx if x.get("que_es") == "subtitulo" and x.get("alto_px", 0) > 0 and not en_crudo(x, fondo)]
    if len(ss) < 5:
        return None
    al = statistics.median(x["alto_px"] for x in ss)
    ys = sorted((x["caja"][1] + x["caja"][3]) / 2 for x in ss)
    q = lambda f: ys[min(len(ys) - 1, int(f * len(ys)))]
    return 0.7 * al, 1.4 * al, q(0.1) - al, q(0.9) + al


def es_fondo(t, fondo, banda=None):
    """Un texto es del fondo si el 60 % de sus palabras estan en el crudo. Si el texto repite la voz (Manu habla del
    libro que tiene en la mano) cuenta como subtitulo solo si tiene el tamano y la altura de los subtitulos."""
    if not fondo or not en_crudo(t, fondo):
        return False
    if t.get("que_es") != "subtitulo":
        return True
    if banda is None:
        return False
    yc = (t["caja"][1] + t["caja"][3]) / 2
    return not (banda[0] <= t.get("alto_px", 0) <= banda[1] and banda[2] <= yc <= banda[3])


def planos_y_sonido(m, cortes, con, tx):
    """Medidas sacadas de lo que medir.py ya guarda (02/10/26): planos, salto de tamano en el corte, zoom dentro del
    plano, silencios muertos, musica en el hook y final en negro."""
    dur = m.get("dur") or 0
    r = {}
    bordes = [0.0] + cortes + [dur]
    planos = [(a, b) for a, b in zip(bordes, bordes[1:]) if b - a > 0.05]
    if planos and dur:
        r["plano_max_s"] = round(max(b - a for a, b in planos), 1)
        r["planos_8s_pct"] = round(sum(b - a for a, b in planos if b - a >= 8) / dur * 100)
    # cara por plano: c = [t, x, y, alto]
    def caras_en(a, b):
        return [c for c in con if a + 0.1 <= c[0] < b - 0.1]
    saltos, zooms = [], []
    for (a, b), (c, e) in zip(planos, planos[1:]):
        h1 = [x[3] for x in caras_en(a, b)][-5:]
        h2 = [x[3] for x in caras_en(c, e)][:5]
        if h1 and h2:
            m1, m2 = statistics.median(h1), statistics.median(h2)
            saltos.append(max(m1, m2) / min(m1, m2))
    for a, b in planos:
        cs = caras_en(a, b)
        if len(cs) >= 8 and b - a >= 1:
            ini = statistics.median(x[3] for x in cs[:4]); fin = statistics.median(x[3] for x in cs[-4:])
            zooms.append(abs(fin / ini - 1) * 100 / (cs[-1][0] - cs[0][0]))
    if saltos:
        r["salto_corte"] = round(statistics.median(saltos), 2)
    if zooms:
        r["zoom_plano_pct_s"] = round(statistics.median(zooms), 2)
    if tx and con:
        W, H = m.get("w") or 1080, m.get("h") or 1920
        r["texto_sobre_cara_pct"] = round(sum(tapa_cara(t, con, W, H) for t in tx) / len(tx) * 100)
    so = m.get("sonido", {})
    voz, cama = so.get("voz_db_10hz") or [], so.get("cama_db_10hz") or []
    if voz and cama:
        n = min(len(voz), len(cama))
        mezcla = [10 * math.log10(10 ** (voz[i] / 10) + 10 ** (cama[i] / 10)) for i in range(n)]
        huecos, corrida = 0, 0
        for x in mezcla[3:n - 3] + [0]:          # sin el primer y el ultimo 0,3 s
            if x < -45:
                corrida += 1
            else:
                huecos += corrida >= 2
                corrida = 0
        r["silencio_muerto_min"] = round(huecos / dur * 60, 1) if dur else None
        habla = [i for i in range(n) if voz[i] > statistics.median(voz) - 6]
        if len(habla) >= 20:
            r["musica_hablando_db"] = round(statistics.median(voz[i] - cama[i] for i in habla), 1)
        vm = so.get("voz_mediana_db")
        if vm is not None and n >= 30:
            r["musica_hook_lu"] = round(vm - statistics.median(cama[:30]), 1)
    luma = m.get("imagen", {}).get("luma") or []
    if luma:
        r["brillo_final"] = round(statistics.mean(luma[-10:]) / 255, 2)
    return r


def por_video(d, video=None, fondo=None):
    m, p, v, t = (leer(d / f) for f in ("medidas.json", "pausas.json", "volumen.json", "textos_resumen.json"))
    if not m:
        return None
    dur = m.get("dur") or 0
    W, H = m.get("w") or 1080, m.get("h") or 1920
    im, so = m.get("imagen", {}), m.get("sonido", {})
    cortes = sorted(c["t"] for c in im.get("cortes", []))
    bordes = [0.0] + cortes + [dur]
    caras = [c for c in im.get("caras", []) if c and len(c) > 3]
    con = [c for c in caras if c[1] is not None and c[3]]
    altos = [c[3] for c in con]
    tx = leer(d / "textos.json") or []
    tx = tx if isinstance(tx, list) else []
    banda = banda_subs(tx, fondo) if fondo else None
    del_fondo = [x for x in tx if es_fondo(x, fondo, banda)]
    if del_fondo:
        tx = [x for x in tx if not es_fondo(x, fondo, banda)]
    extra = textos_en_pantalla(tx, dur, W, H)
    if video and Path(video).exists():
        extra.update(color(video))
    extra.update(planos_y_sonido(m, cortes, con, tx))
    if del_fondo:          # sin los del fondo, "dice otra cosa" sale del textos.json filtrado
        extra["texto_dice_otra_pct"] = round(sum(x.get("que_es") != "subtitulo" for x in tx) / len(tx) * 100) if tx else None
    extra["_det"] = {"tx": tx, "con": con, "W": W, "H": H, "cortes": cortes, "sonido": so, "dur": dur,
                     "fondo": del_fondo}
    n350 = sum((p.get(k) or {}).get("n_350_o_mas", 0) for k in ("dentro_de_frase", "en_coma", "al_cerrar_idea"))
    nt = t.get("textos") or 0
    por_min = lambda n: round(n / dur * 60, 1) if dur else None
    return {
        "dur_s": round(dur, 1),
        "palabras_s": p.get("palabras_por_s"),
        "pausas350_min": por_min(n350) if p else None,
        "voz_lufs": v.get("voz_lufs"),
        "musica_bajo_voz_lu": v.get("musica_bajo_la_voz_lu"),
        "cortes_min": por_min(len(cortes)),
        "seg_sin_corte": med([b - a for a, b in zip(bordes, bordes[1:]) if b > a]),
        "cara_pct": round(med(altos) * 100, 1) if altos else None,
        "cara_y_pct": round(med([c[2] for c in con]) * 100) if con else None,
        "con_cara_pct": round(len(altos) / len(caras) * 100) if caras else None,
        "movimiento": med(im.get("movimiento", [])),
        "subtitulo_px": t.get("alto_px_mediana_subtitulos"),
        "texto_fuera_zona_pct": round(t.get("fuera_de_zona_segura", 0) / nt * 100) if nt else None,
        "texto_dice_otra_pct": round(t.get("dicen_otra_cosa", 0) / nt * 100) if nt else None,
        "sfx_min": por_min(len(so.get("eventos_sfx", []))),
        "sfx_en_corte_min": por_min(sum(1 for e in so.get("eventos_sfx", [])
                                        if any(abs(e.get("pico_t", e["t"]) - c) <= 0.1 for c in cortes))),
        "total_lufs": v.get("total_lufs"),
        **extra,
    }


def tabla(raiz, solo=None, fondo=None):
    """solo: medir solo los videos cuyo nombre contiene alguno de esos stems (antes media los 30 y despues filtraba)."""
    M = Path(raiz) / "_analisis" / "medidas"
    V = Path(raiz) / "videos"
    filas = []
    for d in sorted(x for x in M.iterdir() if x.is_dir() and not x.name.startswith("_")):
        if solo and not any(s in d.name for s in solo):
            continue
        vid = next((V / f"{d.name}{e}" for e in (".mp4", ".mov", ".MP4", ".MOV") if (V / f"{d.name}{e}").exists()), None)
        r = por_video(d, vid, fondo)
        if r:
            filas.append({"video": d.name, **r})
    if not filas:
        sys.exit(f"no hay medidas en {M} (correr kit/medir_todo.sh)")
    mediana = {"video": "MEDIANA", **{c: med([f.get(c) for f in filas]) for c, _ in COLS}}
    return filas, mediana


def imprimir(filas, cols=None):
    cols = cols or ["video"] + [c for c, _ in COLS]
    anchos = {c: max(len(c), *(len(str(f.get(c, ""))) for f in filas)) for c in cols}
    print("  ".join(c.ljust(anchos[c]) for c in cols))
    for f in filas:
        print("  ".join(str("" if f.get(c) is None else f.get(c)).ljust(anchos[c]) for c in cols))


def banco():
    if not BANCO.exists():
        return []
    return list(csv.DictReader(open(BANCO)))


def guardar(creador, raiz, n, mediana):
    filas = [f for f in banco() if f["creador"] != creador]
    filas.append({"creador": creador, "fecha": datetime.date.today().isoformat(), "n_videos": n,
                  "carpeta": str(Path(raiz).expanduser().resolve()).replace(str(Path.home()), "~"),
                  **{c: mediana[c] for c, _ in COLS}})
    campos = ["creador", "fecha", "n_videos", "carpeta"] + [c for c, _ in COLS]
    # se escribe a un temporal y se reemplaza: si algo falla a mitad, el banco no queda vacio
    tmp = BANCO.with_name(f".{BANCO.name}.{datetime.datetime.now():%H%M%S%f}")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore"); w.writeheader(); w.writerows(filas)
    tmp.replace(BANCO)
    print(f"\nbanco: {len(filas)} creadores ({BANCO})")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def mostrar_banco():
    fs = banco()
    if not fs:
        sys.exit("el banco esta vacio")
    imprimir(fs, ["creador", "n_videos"] + [c for c, _ in COLS])
    print("\nrango entre creadores (min / mediana / max):")
    for c, que in COLS:
        xs = [num(f[c]) for f in fs if num(f[c]) is not None]
        if xs:
            print(f"  {c:22} {min(xs):>7} / {round(statistics.median(xs), 2):>7} / {max(xs):>7}   {que}")


INFLADAS = {"sfx_min", "sfx_en_corte_min"}  # el detector cuenta los golpes de la musica (Manu 03/10: 28 por minuto y 0 efectos)


def control_md(raiz):
    """<prueba>/control/CONTROL.md: nada se muestra sin la tarjeta (fallo 4 veces: John, Mateo, Devin v4, Inmenta)."""
    r = Path(raiz).resolve()
    md = (r.parent if re.fullmatch(r"v\d+\w*", r.name) else r) / "CONTROL.md"
    if not md.exists():
        print(f"\nAVISO: falta {md}. Nada se muestra sin la tarjeta: escribir la tabla ahi (plantilla en "
              f"referencia/analisis.md) antes de mostrar.")
    elif re.fullmatch(r"v\d+\w*", r.name) and not re.search(rf"\b{re.escape(r.name)}\b", md.read_text(errors="ignore")):
        print(f"\nAVISO: {md.name} todavia no tiene la {r.name}: sumarla antes de mostrar.")


def leer_efectos(ruta):
    """La lista de efectos del codigo de la mezcla: [[t, "archivo", db], ...], {"efectos": [...]}, [{"t":, "tipo":}] o
    lineas "t tipo". Devuelve [(t, tipo)] ordenada."""
    p = Path(ruta)
    try:
        d = json.loads(p.read_text())
    except ValueError:
        d = None
    if isinstance(d, dict):
        d = d.get("efectos") or d.get("EF") or []
    ef = []
    if isinstance(d, list):
        for e in d:
            if isinstance(e, dict):
                t, tipo = e.get("t", e.get("pico_t")), e.get("tipo") or e.get("archivo") or e.get("nombre") or "?"
            elif isinstance(e, (list, tuple)) and e:
                t, tipo = e[0], (e[1] if len(e) > 1 else "?")
            else:
                continue
            if num(t) is not None:
                ef.append((float(t), Path(str(tipo)).stem))
    elif d is None:
        for l in p.read_text().splitlines():
            x = l.split(None, 1)
            if x and num(x[0].replace(",", ".")) is not None:
                ef.append((float(x[0].replace(",", ".")), (x[1].strip() if len(x) > 1 else "?")))
    return sorted(ef)


def cadenas(xs, hueco, sigue=False, todos=False):
    """Junta los textos (ordenados por t_in) que se tocan en el tiempo (hueco en s) en eventos [t_in, t_out, textos].
    sigue: solo si el texto sigue al anterior (igual, parecido o crece palabra a palabra) y esta a la misma altura.
    todos: devuelve las cajas en lugar de los textos."""
    gs = []
    for x in xs:
        g = gs[-1] if gs else None
        pega = g is not None and x["t_in"] - g[1] <= hueco
        if pega and sigue:
            u = g[3]
            a, b = norm_txt(u["texto"]), norm_txt(x["texto"])
            alto = min(u["caja"][3], x["caja"][3]) - max(u["caja"][1], x["caja"][1]) > 0
            pega = alto and (a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() >= 0.6)
        if pega:
            g[1] = max(g[1], x["t_out"]); g[2].append(x if todos else x["texto"]); g[3] = x
        else:
            gs.append([x["t_in"], x["t_out"], [x if todos else x["texto"]], x])
    return [(a, b, list(dict.fromkeys(ts)) if not todos else ts) for a, b, ts, _ in gs]


def por_evento(fila, efectos=None):
    """Lo que el promedio no ve: los defectos que Leandro ve son puntuales (un texto, un sonido, un segundo). Devin v6:
    "NADIE" tapo la boca 1,5 s y texto_sobre_cara_pct daba 1 %."""
    d = fila.get("_det") or {}
    tx, con, W, H = d.get("tx", []), d.get("con", []), d.get("W", 1080), d.get("H", 1920)
    k = min(1080 / W, 1920 / H)
    dur, cortes, so = d.get("dur", 0), d.get("cortes", []), d.get("sonido", {})
    ej = lambda xs, n=6: "; ".join(xs[:n]) + (f"; y {len(xs) - n} mas" if len(xs) > n else "")
    print(f"\nPOR EVENTO ({fila['video']}): lo que el promedio no ve")
    if d.get("fondo"):
        print(f"  textos del fondo del crudo, fuera de la tarjeta: {len(d['fondo'])} (" +
              ej(sorted({x['texto'] for x in d['fondo']}), 5) + ")")
    # texto sobre la cara: los textos que se tocan en el tiempo son un solo evento ("Y ESO", "Y ESO NO", "NADIE")
    ev = cadenas(sorted((x for x in tx if tapa_cara(x, con, W, H)), key=lambda x: x["t_in"]), 0.1)
    ev.sort(key=lambda g: g[1] - g[0], reverse=True)
    print(f"  texto sobre la cara: {len(ev)}" + (" (ninguno puede tapar boca o nariz; el mas largo primero; el OCR va a "
          "3 cps, puede durar hasta 0,33 s mas): " + ej([f"«{' / '.join(ts)}» {a:.2f}-{b:.2f} ({b - a:.2f} s)"
                                                       for a, b, ts in ev]) if ev else ""))
    # letra chica: por bloque de tiempo, no texto por texto (una captura de pantalla trae 30)
    bl = cadenas(sorted((x for x in tx if 0 < x.get("alto_px", 0) * k < 40), key=lambda x: x["t_in"]), 0.5, todos=True)
    print(f"  tramos con letra de menos de 40 px: {len(bl)}" + (" (si se tiene que leer, agrandarla; si es una captura "
          "de fondo, que no compita): " + ej([f"{a:.2f}-{b:.2f} {len(xs)} textos, {min(round(x['alto_px'] * k) for x in xs)}"
                                          f"-{max(round(x['alto_px'] * k) for x in xs)} px (" + ", ".join(
                                              dict.fromkeys(x['texto'] for x in xs[:3])) + ")" for a, b, xs in bl]) if bl else ""))
    # subtitulos de un instante: una sola muestra del OCR, sin contar los que crecen palabra a palabra
    ss = [x for x in tx if x.get("que_es") == "subtitulo" and x.get("alto_px", 0) > 0]
    tam = statistics.median(x["alto_px"] for x in ss) if ss else 0     # sin las palabras de una captura que repiten la voz
    ss = sorted((x for x in ss if x["alto_px"] >= 0.75 * tam), key=lambda x: x["t_in"])
    subs = [g for g in cadenas(ss, 0.05, sigue=True) if g[1] - g[0] <= 0.34]
    print(f"  subtitulos vistos en una sola muestra del OCR (0,33 s o menos): {len(subs)}" + (
        ". El OCR va a 3 cps y no ve los de menos de 0,25 s: revisar en el codigo de los subtitulos que ninguno dure menos "
        "de 0,25 s: " + ej([f"«{ts[0]}» {a:.2f}" for a, b, ts in subs]) if subs else ""))
    voz, cama, vm = so.get("voz_db_10hz") or [], so.get("cama_db_10hz") or [], so.get("voz_mediana_db")
    if cama and vm is not None:
        suena = next((i for i, c in enumerate(cama) if vm - c <= 25), None)
        if suena is None:
            print("  musica: no llega a 25 LU de la voz en todo el video (muda o no hay)")
        elif suena >= 10:
            print(f"  musica muda al arrancar: recien suena a {suena / 10:.1f} s (a 25 LU o menos de la voz). Si no es un "
                  f"hook sin musica a proposito, arrancar la pista donde ya suena")
        else:
            print(f"  musica al arrancar: suena desde {suena / 10:.1f} s")
    tl = so and fila.get("total_lufs")
    if tl is not None and not (-15 <= tl <= -13):
        print(f"  AVISO: la mezcla da {tl} LUFS: ¿es el archivo que se entrega? La tarjeta se corre sobre la entrega "
              f"normalizada (-14), no sobre el render (Devin v6: 8 de 10 FUERA salian del render a -17,1)")
    if not efectos:
        print("  efectos: el detector cuenta la musica (sfx_min no se compara). Pasar la lista del codigo de la mezcla "
              "con --efectos <archivo> para contarlos por tipo, repetidos y sin corte cerca")
        return
    from collections import Counter
    por_tipo = Counter(t for _, t in efectos)
    print(f"  efectos (del codigo): {len(efectos)} en {dur:.0f} s, {len(efectos) / dur * 30:.1f} cada 30 s; por tipo: " +
          ", ".join(f"{t} {n}" for t, n in por_tipo.most_common()))
    mas5 = [f"{t} {n}" for t, n in por_tipo.items() if n > 5]
    seguidos = [f"{t} en {a:.2f} y {b:.2f}" for (a, t), (b, u) in zip(efectos, efectos[1:]) if t == u]
    cerca = []
    for i, (a, t) in enumerate(efectos):
        b = next((b for b, u in efectos[i + 1:] if u == t), None)
        if b is not None and b - a < 10:
            cerca.append(f"{t} {a:.2f} y {b:.2f}")
    huerf = [f"{t} {a:.2f}" for a, t in efectos if not any(abs(a - c) <= 0.3 for c in cortes)]
    if mas5:
        print("    mas de 5 veces el mismo: " + ej(mas5))
    if seguidos:
        print(f"    dos iguales seguidos: {len(seguidos)}: " + ej(seguidos))
    if cerca:
        print(f"    el mismo en menos de 10 s: {len(cerca)}: " + ej(cerca))
    print(f"    sin cambio de imagen a 0,3 s o menos (huerfanos o atados a tiempos viejos): {len(huerf)}" +
          (": " + ej(huerf) if huerf else ""))


def comparar(creador, filas, mediana, solo=None, anterior=None, efectos=None, raiz=None, fondo=None):
    ref = next((f for f in banco() if f["creador"].lower() == creador.lower()), None)
    if not ref:
        sys.exit(f"{creador} no esta en el banco; creadores: {', '.join(f['creador'] for f in banco())}")
    rdir = Path(ref["carpeta"].replace("~", str(Path.home()), 1))
    rf, _ = tabla(rdir, solo) if (rdir / "_analisis" / "medidas").exists() else ([], None)
    if solo:
        rf = [f for f in rf if any(x in f["video"] for x in solo)]
        if not rf:
            sys.exit(f"ningun video de {creador} coincide con {solo}")
        ref = {**ref, "n_videos": len(rf), **{c: med([f.get(c) for f in rf]) for c, _ in COLS}}
    if len(filas) > 1:
        print(f"\nAVISO: hay {len(filas)} videos en el control; se compara su mediana. Una version por carpeta.")
    ant = None
    if anterior:
        _, ant = tabla(anterior, fondo=fondo)
    que = f"{len(rf)} videos del formato" if solo else f"{ref['n_videos']} videos, todos los formatos"
    print(f"\nTarjeta de control: nuestro render contra {creador} ({que})")
    print(f"  {'medida':22} {'nuestro':>9}" + (f" {'anterior':>9}" if ant else "") +
          f" {'creador (mediana)':>18} {'rango por video':>18}  ")
    pref = {k: v for k, v in (leer(PREF) or {}).items() if not k.startswith("_")}
    fuera, notas, peor = 0, [], []
    for c, que in COLS:
        nos, cr = mediana.get(c), num(ref.get(c))
        xs = [f[c] for f in rf if f.get(c) is not None]
        rango = f"{min(xs)} a {max(xs)}" if xs else ""
        marca, banda = "", None
        if c in INFLADAS:
            marca = "  (detector inflado por la musica: no se compara)"
        elif nos is not None and c in pref:
            lo, hi = pref[c].get("min"), pref[c].get("max")
            banda = (lo, hi)
            ok = (lo is None or nos >= lo) and (hi is None or nos <= hi)
            marca = "  ok (preferencia)" if ok else "  <-- FUERA de la preferencia"
            fuera += 0 if ok else 1
            notas.append(f"  {c}: {pref[c]['por']}")
        elif nos is not None and xs:
            banda = (min(xs), max(xs))
            if not (min(xs) <= nos <= max(xs)):
                marca, fuera = "  <-- FUERA", fuera + 1
        va = ant.get(c) if ant else None
        if banda and nos is not None and va is not None:
            lejos = lambda x: max(0, (banda[0] - x) if banda[0] is not None else 0, (x - banda[1]) if banda[1] is not None else 0)
            if lejos(nos) > lejos(va) + 1e-9:
                marca += "  EMPEORO"
                peor.append(c)
        col_ant = (f" {'' if va is None else va:>9}" if ant else "")
        print(f"  {c:22} {'' if nos is None else nos:>9}{col_ant} {'' if cr is None else cr:>18} {rango:>18}{marca}")
    print(f"\n{fuera} medidas para corregir o explicar antes de mostrar (formato del crudo, decision aprobada).")
    if ant:
        print(f"Contra la version anterior ({Path(anterior).name}): {len(peor)} empeoraron" +
              (f" ({', '.join(peor)}): un arreglo no rompe otra cosa, corregir o explicar" if peor else ""))
    if notas:
        print("Preferencias de Leandro (mandan sobre el creador):\n" + "\n".join(notas))
    for f in filas:
        por_evento(f, efectos)
    if raiz:
        control_md(raiz)


def rangos(xs):
    orden = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and xs[orden[j + 1]] == xs[orden[i]]:
            j += 1
        for k in range(i, j + 1):
            r[orden[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = rangos(a), rangos(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


def vistas_de(raiz, stem):
    info = Path(raiz) / "videos" / f"{stem}.info.json"
    d = leer(info) if info.exists() else {}
    v = d.get("view_count") or d.get("play_count")
    if v:
        return v
    for nombre in ("reels_todos.csv", "vistas.csv"):          # vistas.csv: codigo,vistas[,fijado] a mano
        csvp = Path(raiz) / "_analisis" / nombre
        if csvp.exists():
            for f in csv.DictReader(open(csvp)):
                if f["codigo"] and f["codigo"] in stem:
                    if f.get("fijado") in ("1", "True", "true"):
                        return None             # los fijados no entran a "que separa"
                    return int(f["vistas"])
    return None


def separa(raiz, filas):
    """Que medidas acompanan a las vistas. Con menos de 10 videos no se concluye nada; controlar fecha, tema,
    duracion y re-subidas antes de creerle (Heras: lo que separaba era plano mediano, hueco y hook sin musica)."""
    xs = [(f, vistas_de(raiz, f["video"])) for f in filas]
    xs = [(f, v) for f, v in xs if v]
    n = len(xs)
    print(f"\nQue separa a los mas vistos ({n} videos con vistas)")
    if n < 6:
        print("  muy pocos videos con vistas: no se puede"); return
    if n < 10:
        print("  AVISO: menos de 10 videos; tomarlo como pista, no como regla")
    xs.sort(key=lambda x: -x[1])
    k = max(2, n // 3)
    arriba, abajo = [f for f, _ in xs[:k]], [f for f, _ in xs[-k:]]
    print(f"  {'medida':22} {'rho':>6} {'top ' + str(k):>9} {'ultimos ' + str(k):>11}")
    res = []
    for c, que in COLS:
        par = [(f[c], v) for f, v in xs if f.get(c) is not None]
        if len(par) < 6:
            continue
        rho = spearman([a for a, _ in par], [b for _, b in par])
        res.append((abs(rho), c, rho, med([f.get(c) for f in arriba]), med([f.get(c) for f in abajo])))
    for _, c, rho, a, b in sorted(res, reverse=True):
        marca = "  <--" if abs(rho) >= 0.4 else ""
        print(f"  {c:22} {rho:6.2f} {'' if a is None else a:>9} {'' if b is None else b:>11}{marca}")
    print("  rho de -1 a 1: + mas de esto en los mas vistos. Solo |rho| >= 0,4 es pista.")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    if a[0] == "--banco":
        mostrar_banco(); return
    raiz = a[0]
    opc = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    fondo, de = fondo_de(raiz, opc("--crudo"))
    if de:
        print(f"OCR sin el fondo: {len(fondo)} palabras del crudo ({de}) no cuentan como texto de la edicion")
    filas, mediana = tabla(raiz, fondo=fondo)
    imprimir(filas + [mediana])
    out = Path(raiz) / "_analisis" / "numeros.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["video"] + [c for c, _ in COLS], extrasaction="ignore")
        w.writeheader(); w.writerows(filas + [mediana])
    if "--guardar" in a:
        guardar(a[a.index("--guardar") + 1], raiz, len(filas), mediana)
    if "--comparar" in a:
        solo = None
        if "--videos" in a:            # con comas o con espacios (con espacios antes tomaba solo el primero)
            i, solo = a.index("--videos") + 1, []
            while i < len(a) and not a[i].startswith("--"):
                solo += [s for s in a[i].split(",") if s]; i += 1
        ef = leer_efectos(opc("--efectos")) if opc("--efectos") else None
        comparar(a[a.index("--comparar") + 1], filas, mediana, solo, anterior=opc("--anterior"), efectos=ef, raiz=raiz,
                 fondo=fondo)
    if "--separa" in a:
        separa(raiz, filas)


if __name__ == "__main__":
    main()
