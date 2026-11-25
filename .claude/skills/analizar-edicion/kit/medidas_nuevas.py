#!/usr/bin/env python3
"""Medidas que faltaban en Devin y Heras (cruce del 29/09/26): texto en pantalla, pausas de la voz y volumen en LUFS.

Uso:  python medidas_nuevas.py <video.mp4> <_analisis>
Necesita antes: palabras/<stem>.json (palabras.py) y medidas/<stem>/ (medir.py, con stems/).
Deja en _analisis/medidas/<stem>/:
  textos.json / textos.txt   cada texto en pantalla (OCR de Apple): cuándo entra y sale, alto en px, dónde está,
                             si queda dentro de la zona segura de anuncios, si repite la voz o dice otra cosa,
                             y dónde queda respecto de la cara
  pausas.json / pausas.txt   silencios entre palabras: dentro de la frase, en coma, al cerrar una idea
  volumen.json               LUFS del video, de la voz y de música+efectos (perceptual, no RMS)
y suma textos y pausas a linea.txt.
Suma tambien a linea_fondo.txt (03/10/26, lo crea medir.py con los golpes de la musica) el texto del fondo que lee el
OCR: del crudo si hay crudo.json (kit/crudo.py), o posible si vuelve una y otra vez al mismo lugar sin que lo diga la voz.
"""
from __future__ import annotations

import difflib, json, re, subprocess, sys, tempfile

import numpy as np
import soundfile as sf
from pathlib import Path

KIT = Path(__file__).resolve().parent
FPS_OCR = 3.0
ZONA = (65, 270, 1015, 1248)  # x0, y0, x1, y1 en 1080x1920: fuera de esto lo tapa la interfaz de un anuncio de Reels


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9áéíóúñü%$]+", " ", s.lower()).strip()


def parecida(tok: str, dichas: list[str]) -> bool:
    """El OCR agarra palabras a medio escribir o con letras raras: vale si una contiene a la otra o se parecen."""
    for d in dichas:
        if not d:
            continue
        if tok == d or (len(tok) >= 3 and (tok in d or d in tok)) or (len(tok) <= 2 and tok == d):
            return True
        if difflib.SequenceMatcher(None, tok, d).ratio() >= 0.7:
            return True
    return False


def probe(v: Path):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height:format=duration", "-of", "json", str(v)]))
    return o["streams"][0]["width"], o["streams"][0]["height"], float(o["format"]["duration"])


# ------------------------------------------------------------------ texto en pantalla
def ocr_video(v: Path) -> list[tuple[float, list[dict]]]:
    res = []
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vf", f"fps={FPS_OCR}",
                        "-q:v", "3", f"{td}/%05d.jpg"], check=True)
        fr = sorted(Path(td).glob("*.jpg"))
        for i in range(0, len(fr), 40):
            lote = fr[i:i + 40]
            out = subprocess.run([str(KIT / "ocr"), *map(str, lote)], capture_output=True, text=True).stdout
            for linea in out.splitlines():
                d = json.loads(linea)
                k = int(Path(d["img"]).stem) - 1
                res.append((round(k / FPS_OCR, 2), d.get("textos", [])))
    return sorted(res)


def cara_en(caras, t):
    """Cara más cercana en el tiempo: (arriba, abajo, centro_x, alto) en fracciones, o None."""
    best = min(caras, key=lambda c: abs(c[0] - t)) if caras else None
    if not best or not best[3] or abs(best[0] - t) > 0.5:
        return None
    _, cx, cy, h = best
    return cy - h / 2, cy + h / 2, cx, h


def textos(v: Path, W: int, H: int, palabras: list[dict], caras: list) -> list[dict]:
    muestras = ocr_video(v)
    abiertos: dict[str, dict] = {}
    cerrados: list[dict] = []
    paso = 1 / FPS_OCR
    for t, dets in muestras:
        vistos = set()
        for d in dets:
            n = norm(d["t"])
            if d["c"] < 0.5 or len(re.sub(r"[^a-záéíóúñü]", "", n)) < 2:
                continue
            x0, y0 = d["x"] * W, d["y"] * H
            x1, y1 = x0 + d["w"] * W, y0 + d["h"] * H
            key = n
            vistos.add(key)
            if key in abiertos and t - abiertos[key]["t_out"] <= 2.1 * paso:
                a = abiertos[key]
                a["t_out"] = t
                a["alto_px"] = max(a["alto_px"], round(y1 - y0))
                a["caja"] = [min(a["caja"][0], round(x0)), min(a["caja"][1], round(y0)),
                             max(a["caja"][2], round(x1)), max(a["caja"][3], round(y1))]
            else:
                if key in abiertos:
                    cerrados.append(abiertos.pop(key))
                abiertos[key] = {"texto": d["t"], "t_in": t, "t_out": t, "alto_px": round(y1 - y0),
                                 "caja": [round(x0), round(y0), round(x1), round(y1)]}
        for key in [k for k, a in abiertos.items() if k not in vistos and t - a["t_out"] > 2.1 * paso]:
            cerrados.append(abiertos.pop(key))
    cerrados += abiertos.values()
    # todo se pasa a como se ve en un Reel de 1080x1920: un video chico se agranda y uno horizontal va al medio con
    # barras (02/10/26: los 720x1280 y los 1440x1080 de Casaubon, John y Barsol median la letra en otra escala)
    s = min(1080 / W, 1920 / H)
    ox, oy = (1080 - W * s) / 2, (1920 - H * s) / 2
    for a in cerrados:
        a["t_out"] = round(a["t_out"] + paso, 2)
        x0, y0, x1, y1 = a["caja"]
        X0, Y0, X1, Y1 = x0 * s + ox, y0 * s + oy, x1 * s + ox, y1 * s + oy
        T = 20  # tolerancia: la caja del OCR incluye sombra y descendentes
        a["zona_segura"] = (X0 >= ZONA[0] - T and Y0 >= ZONA[1] - T and X1 <= ZONA[2] + T and Y1 <= ZONA[3] + T)
        a["alto_px_1920"] = round(a["alto_px"] * s)
        a["y_pct"] = [round(100 * Y0 / 1920), round(100 * Y1 / 1920)]
        # ¿repite la voz? palabras dichas cerca
        dichas = [x for w in palabras if a["t_in"] - 2.0 <= w["start"] <= a["t_out"] + 0.8 for x in norm(w["word"]).split()]
        toks = [x for x in norm(a["texto"]).split() if x]
        hit = sum(1 for x in toks if parecida(x, dichas))
        a["repite_voz"] = round(hit / len(toks), 2) if toks else 0.0
        a["que_es"] = "subtitulo" if a["repite_voz"] >= 0.6 else "dice_otra_cosa"
        c = cara_en(caras, (a["t_in"] + a["t_out"]) / 2)
        if c:
            arriba, abajo, _, _ = c
            ty0, ty1 = y0 / H, y1 / H
            if ty1 < arriba:
                a["vs_cara"] = "arriba de la cabeza"
            elif ty0 > abajo + 0.12:
                a["vs_cara"] = "lejos abajo"
            elif ty0 >= abajo - 0.02:
                a["vs_cara"] = "bajo el mentón"
            else:
                a["vs_cara"] = "sobre la cara"
        else:
            a["vs_cara"] = "sin cara"
    cerrados.sort(key=lambda a: a["t_in"])
    return cerrados


# ------------------------------------------------------------------ pausas
def pausas(pal: dict, voz_wav: Path) -> dict:
    """Silencios reales de la voz (stem de Demucs, cada 10 ms) atribuidos a la palabra anterior y su puntuación.
    Los tiempos por palabra de Groq vienen pegados (fin = inicio de la siguiente): no sirven para medir huecos."""
    words = pal.get("words", [])
    texto = pal.get("text", "")
    toks = re.findall(r"[\w'%$.,]+[.,!?;:…]*|[.,!?;:…]", texto)
    marcas, j = [], 0
    for w in words:
        nw = norm(w["word"])
        marca = ""
        for k in range(j, min(j + 4, len(toks))):
            if norm(toks[k]) == nw:
                m = re.search(r"[.,!?;:…]+$", toks[k])
                marca = m.group(0) if m else ""
                j = k + 1
                break
        marcas.append(marca)
    a, sr = sf.read(voz_wav)
    a = a.mean(1) if a.ndim == 2 else a
    hop = sr // 100
    n = len(a) // hop
    e = 20 * np.log10(np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    habla = e > np.percentile(e, 95) - 22
    ini = words[0]["start"] if words else 0
    fin = words[-1]["end"] if words else 0
    gaps, i = [], int(ini * 100)
    while i < min(n, int(fin * 100)):
        if not habla[i]:
            k = i
            while k < n and not habla[k]:
                k += 1
            ms = (k - i) * 10
            if ms >= 60:
                t0 = i / 100
                prev = max((x for x in range(len(words)) if words[x]["start"] <= t0), default=0)
                sig = min(prev + 1, len(words) - 1)
                tipo = ("idea" if any(c in marcas[prev] for c in ".!?…")
                        else "coma" if any(c in marcas[prev] for c in ",;:") else "frase")
                gaps.append({"t": round(t0, 2), "ms": ms, "tipo": tipo,
                             "entre": f"{words[prev]['word'].strip()} | {words[sig]['word'].strip()}"})
            i = k
        else:
            i += 1
    # cierres de idea sin ningún silencio medible
    con_gap = {g["entre"].split(" | ")[0] + str(round(g["t"])) for g in gaps}

    def resumen(lst):
        xs = sorted(x["ms"] for x in lst)
        if not xs:
            return None
        return {"n": len(xs), "mediana_ms": xs[len(xs) // 2], "max_ms": xs[-1], "n_350_o_mas": sum(x >= 350 for x in xs)}

    ideas = sum(1 for m in marcas[:-1] if any(c in m for c in ".!?…"))
    dur_habla = fin - ini
    return {"palabras_por_s": round(len(words) / dur_habla, 2) if dur_habla else None,
            "cierres_de_idea_en_el_texto": ideas,
            "dentro_de_frase": resumen([g for g in gaps if g["tipo"] == "frase"]),
            "en_coma": resumen([g for g in gaps if g["tipo"] == "coma"]),
            "al_cerrar_idea": resumen([g for g in gaps if g["tipo"] == "idea"]),
            "silencio_total_s": round(sum(g["ms"] for g in gaps) / 1000, 2),
            "mas_largas": sorted(gaps, key=lambda g: -g["ms"])[:10], "todas": gaps}


# ------------------------------------------------------------------ volumen
def lufs(args: list[str]) -> float | None:
    o = subprocess.run(["ffmpeg", "-nostdin", *args, "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", o)
    return float(m[-1]) if m else None


def volumen(v: Path, st: Path) -> dict:
    tot = lufs(["-i", str(v), "-af", "ebur128"])
    voz = lufs(["-i", str(st / "vocals.wav"), "-af", "ebur128"])
    acc = lufs(["-i", str(st / "drums.wav"), "-i", str(st / "bass.wav"), "-i", str(st / "other.wav"),
                "-filter_complex", "amix=inputs=3:normalize=0,ebur128"])
    return {"total_lufs": tot, "voz_lufs": voz, "musica_y_efectos_lufs": acc,
            "musica_bajo_la_voz_lu": round(voz - acc, 1) if voz is not None and acc is not None else None}


def main():
    v, an = Path(sys.argv[1]), Path(sys.argv[2])
    md = an / "medidas" / v.stem
    pal = json.loads((an / "palabras" / f"{v.stem}.json").read_text())
    med = json.loads((md / "medidas.json").read_text())
    W, H, dur = probe(v)
    tx = textos(v, W, H, pal.get("words", []), med["imagen"]["caras"])
    (md / "textos.json").write_text(json.dumps(tx, ensure_ascii=False, indent=1))
    with open(md / "textos.txt", "w") as f:
        for a in tx:
            zs = "" if a["zona_segura"] is None else ("zona OK" if a["zona_segura"] else "FUERA de zona segura")
            f.write(f"{a['t_in']:6.2f}-{a['t_out']:6.2f}  {a['alto_px']:4d}px  y {a['y_pct'][0]}-{a['y_pct'][1]}%  "
                    f"{zs:22s} {a['que_es']:15s} {a['vs_cara']:20s} «{a['texto']}»\n")
    pz = pausas(pal, md / "stems" / "vocals.wav")
    (md / "pausas.json").write_text(json.dumps(pz, ensure_ascii=False, indent=1))
    with open(md / "pausas.txt", "w") as f:
        f.write(f"palabras por segundo: {pz['palabras_por_s']} · cierres de idea en el texto: {pz['cierres_de_idea_en_el_texto']} · silencio total {pz['silencio_total_s']} s\n")
        for k in ("dentro_de_frase", "en_coma", "al_cerrar_idea"):
            f.write(f"{k}: {pz[k]}\n")
        f.write("más largas:\n")
        for g in pz["mas_largas"]:
            f.write(f"  {g['t']:6.2f}  {g['ms']:5d} ms  {g['tipo']:6s} {g['entre']}\n")
    vol = volumen(v, md / "stems") if (md / "stems" / "vocals.wav").exists() else {}
    (md / "volumen.json").write_text(json.dumps(vol, indent=1))
    # sumar a la línea de tiempo
    lin = (md / "linea.txt").read_text().splitlines() if (md / "linea.txt").exists() else []
    lin = [l for l in lin if "▭ TEXTO" not in l and "⏸ PAUSA" not in l]
    ev = [(float(l[:6]), l) for l in lin if l[:6].strip()]
    for a in tx:
        ev.append((a["t_in"], f"{a['t_in']:6.2f}   ▭ TEXTO «{a['texto']}» hasta {a['t_out']:.2f}, {a['alto_px']}px, "
                               f"y {a['y_pct'][0]}-{a['y_pct'][1]}%, {a['que_es']}, {a['vs_cara']}"
                               + ("" if a["zona_segura"] in (None, True) else ", FUERA de zona segura")))
    for g in pz["todas"]:
        if g["ms"] >= 120:
            ev.append((g["t"], f"{g['t']:6.2f}   ⏸ PAUSA {g['ms']} ms ({g['tipo']})"))
    ev.sort(key=lambda e: e[0])
    (md / "linea.txt").write_text("\n".join(l for _, l in ev) + "\n")
    fuera = sum(1 for a in tx if a["zona_segura"] is False)
    subs = sorted(a.get("alto_px_1920", a["alto_px"]) for a in tx if a["que_es"] == "subtitulo")  # px de 1080x1920
    res = {"textos": len(tx), "subtitulos": len(subs), "dicen_otra_cosa": len(tx) - len(subs),
           "fuera_de_zona_segura": fuera, "alto_px_mediana_subtitulos": subs[len(subs) // 2] if subs else None,
           "alto_px_min": subs[0] if subs else None, "alto_px_max": subs[-1] if subs else None}
    (md / "textos_resumen.json").write_text(json.dumps(res, indent=1))
    print(f"OK {v.stem}: {len(tx)} textos ({fuera} fuera de zona), letra mín {min((a['alto_px'] for a in tx), default=0)} px, "
          f"pausas idea {pz['al_cerrar_idea']}, música {vol.get('musica_bajo_la_voz_lu')} LU bajo la voz")
    try:  # salida nueva (03/10/26): si falla, lo de siempre sigue igual
        fondo_a_linea(md, an.parent, tx, W, H)
    except Exception as e:
        print(f"AVISO linea_fondo.txt sin el texto del fondo: {e}", file=sys.stderr)


# ------------------------------------------------------------------ linea_fondo.txt (03/10/26)
def textos_del_fondo(tx: list[dict], raiz: Path, W: int, H: int) -> list[tuple[dict, str]]:
    """Texto que el OCR lee en el fondo (libro, cuadro, remera), que no es texto de la edicion (informe de errores
    frecuentes, 03/10/26). Dos fuentes:
      del crudo  con <raiz>/crudo.json o <raiz>/../crudo.json (kit/crudo.py): la misma regla que la tarjeta (numeros.py)
      posible    dice otra cosa que la voz y el OCR lo lee a ratos en el mismo lugar: 3 veces o mas a lo largo de 5 s
                 o mas (Casaubon: KEITH HARING y HUMANISM en el cuadro de atras), y no tiene el tamano y la altura
                 de los subtitulos (Valentina: los subtitulos que se escriben letra a letra). Confirmar con un cuadro."""
    res, usados, banda = [], set(), None
    try:
        sys.path.insert(0, str(KIT))
        import numeros as nu
        fondo, de = nu.fondo_de(raiz)
        banda = nu.banda_subs(tx, fondo)
        if fondo:
            for i, a in enumerate(tx):
                if nu.es_fondo(a, fondo, banda):
                    res.append((a, f"del crudo ({de.name})"))
                    usados.add(i)
    except Exception as e:
        print(f"AVISO texto del fondo desde crudo.json: {e}", file=sys.stderr)
    grupos: list[dict] = []
    for i, a in enumerate(tx):
        if i in usados or a.get("que_es") != "dice_otra_cosa":
            continue
        x0, y0, x1, y1 = a["caja"]
        cy = (y0 + y1) / 2
        if banda and banda[0] <= a.get("alto_px", 0) <= banda[1] and banda[2] <= cy <= banda[3]:
            continue  # tamano y altura de subtitulo: es la edicion leida a medias, no el fondo
        g = next((g for g in grupos if abs(g["cy"] - cy) <= 0.02 * H and x0 <= g["x1"] and x1 >= g["x0"]), None)
        if g is None:
            grupos.append({"cy": cy, "x0": x0, "x1": x1, "i": [i]})
        else:
            g["x0"], g["x1"] = min(g["x0"], x0), max(g["x1"], x1)
            g["i"].append(i)
    for g in grupos:
        xs = [tx[i] for i in g["i"]]
        lapso = max(a["t_out"] for a in xs) - min(a["t_in"] for a in xs)
        if len(xs) >= 3 and lapso >= 5:
            res += [(a, f"posible: vuelve {len(xs)} veces al mismo lugar en {lapso:.0f} s y no lo dice la voz") for a in xs]
    return sorted(res, key=lambda r: r[0]["t_in"])


def fondo_a_linea(md: Path, raiz: Path, tx: list[dict], W: int, H: int):
    """Suma el texto del fondo a linea_fondo.txt (lo crea medir.py con los golpes de la musica). linea.txt no cambia."""
    lf = md / "linea_fondo.txt"
    previo = lf.read_text().splitlines() if lf.exists() else []
    cab = [l for l in previo if l.startswith("#") and not l.startswith("# texto del fondo")]
    if not cab:
        cab = ["# linea_fondo.txt: lo que NO es edicion, para descontarlo al leer linea.txt",
               "# ♫ golpe de la musica · ♪≈ SFX que cae en un golpe (probable musica) · ▭ FONDO texto del fondo (OCR)",
               "# sin golpes de la musica: medir.py de antes del 03/10/26"]
    ev = [(float(l[:6]), l) for l in previo if not l.startswith("#") and l[:6].strip() and "▭ FONDO" not in l]
    fon = textos_del_fondo(tx, raiz, W, H)
    for a, por in fon:
        ev.append((a["t_in"], f"{a['t_in']:6.2f}   ▭ FONDO «{a['texto']}» hasta {a['t_out']:.2f}, {a['alto_px']}px, "
                               f"y {a['y_pct'][0]}-{a['y_pct'][1]}%, {por}"))
    nc = sum(1 for _, p in fon if p.startswith("del crudo"))
    cab.append(f"# texto del fondo: {nc} del crudo y {len(fon) - nc} posibles, de {len(tx)} textos del OCR "
               "(siguen tambien en linea.txt y textos.txt)")
    ev.sort(key=lambda e: e[0])
    lf.write_text("\n".join(cab + [l for _, l in ev]) + "\n")


if __name__ == "__main__":
    main()
