#!/usr/bin/env python3
"""EJEMPLO de plan (clip 10 de Manu "Mi miedo era que las chicas no me den bola", 2ª vuelta 19/10/26): preparar.sh lo
copia a <T>/escenas/plan.py; reescribir BR, CLAVE, ESCENAS, TITULO, TIPEOS y EFECTOS para cada guion (tiempos de palabras.txt).
Escribe remotion/src/datos.json y corta cada escena a remotion/public/media/esc_NN.mp4 (1080 x ALTO, 30 cps, sin audio).

uso: cd <T>/escenas && ~/.local/share/demucs-venv/bin/python plan.py
Reglas de la escena (referencia/estilo.md): entra con la primera palabra de la frase, 1,2-3 s, 8-10 por minuto, tope
45 % del video y de cada tramo de 30 s, los últimos 10-15 s solo cara, corte seco al entrar y salir como Deh (el fundido
de 6 cuadros que pidió Manu queda como opción: estilo.json escenas.fundido_cuadros), subtítulo encima en el mismo lugar. Video antes que foto; foto solo si es real, con paneo lineal 64-145 px/s.
"""
import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

AQUI = Path(__file__).resolve().parent
MEDIA = AQUI / "remotion/public/media"
FPS = 30
BARRA = 130                      # franja negra arriba y abajo (Deh: 98-191 px); la escena ocupa 1080 x 1660
ALTO = 1920 - 2 * BARRA
BR = Path.home() / "Trabajo/1 Clientes/Manu Casaubon/03-produccion/B-Roll Manu/5 Personal/2015 Manu de chico"
ESC = AQUI

CLAVE: list[str] = []          # Deh: todo el subtítulo blanco, sin palabra en otro color (juez1)
ESTILO = json.load(open(Path.home() / ".claude/skills/edicion-escenas/estilo.json"))
FUNDIDO = ESTILO["escenas"].get("fundido_cuadros", 0)     # 0 = corte seco (por defecto)
CONTRASTE = ESTILO.get("camara", {}).get("contraste", 1.0)

# escena: t0 = primera palabra de la frase (palabras.txt), t1 = salida; src, desde (s del clip), foco x (0-1) del recorte,
# vf (opcional) = filtro ffmpeg extra para ese clip (p. ej. aclarar uno oscuro)
ESCENAS = [
    dict(t0=2.57, t1=4.46, src=BR / "VID_20150620_234323948.mp4", desde=7.3, foco=0.45,
         frase="Entonces por eso yo no hacía contenido", que_se_ve="Manu adolescente hablándole al celu (2015)"),
    dict(t0=4.46, t1=6.54, src=BR / "VID_20150620_233038709.mp4", desde=13.8, foco=0.58,
         frase="O por lo menos si lo hacía no quería que nadie lo vea", que_se_ve="Manu adolescente grabándose con un amigo atrás"),
    dict(t0=6.54, t1=8.75, src=ESC / "chicas/mixkit_42299_1080.mp4", desde=2.0, foco=0.5,
         frase="Porque yo decía, yo no quiero quedarme sin chicas", que_se_ve="dos chicas divirtiéndose de noche"),
    dict(t0=16.08, t1=18.63, src=ESC / "conflicto/mixkit_4504_1080.mp4", desde=4.0, foco=0.42,
         frase="Era el miedo a tener un conflicto", que_se_ve="una pareja discutiendo"),
    dict(t0=21.30, t1=23.01, src=ESC / "grito/mixkit_42242_1080.mp4", desde=1.5, foco=0.45,
         frase="el miedo de si me expreso me caga pedo", que_se_ve="alguien gritando con bronca"),
    dict(t0=24.24, t1=26.44, src=ESC / "expresarse/mixkit_261_1080.mp4", desde=8.6, foco=0.52,
         frase="Bueno, en algún lado de tu vida, en algún momento", que_se_ve="una chica hablándole a sus compañeros"),
    dict(t0=34.74, t1=37.40, src=ESC / "escenario/mixkit_43400_1080.mp4", desde=3.0, foco=0.5,
         frase="cuando era chico en alguna obra del colegio salió", que_se_ve="un escenario de teatro con luces"),
    dict(t0=37.40, t1=39.26, src=ESC / "microfono/mixkit_4632_1080.mp4", desde=10.2, foco=0.62,
         vf="eq=brightness=0.06:contrast=1.15:gamma=1.3",   # el clip es muy oscuro: se ve el salón
         frase="salió y se cayó", que_se_ve="un micrófono en un escenario frente al público"),
    dict(t0=39.26, t1=41.20, src=ESC / "amigos_rien/mixkit_42583_1080.mp4", desde=4.0, foco=0.78,
         frase="y todos se rieron", que_se_ve="un grupo de amigos riéndose"),
]

TITULO = dict(t0=0.30, t1=2.50, l1="Lo que me FRENA", l2="a comunicar")   # sus palabras (12,18 s), nada inventado
TIPEOS = [dict(t0=49.38, t1=50.41, texto="TRABAS INTERNAS"), dict(t0=54.46, t1=55.405, texto="PROCESO INTERNO")]
EFECTOS: list[tuple] = [(49.38, "tecleo_celular"), (54.46, "clic_select")]


def cortar(i, e):
    out = MEDIA / f"esc_{i:02d}.{'jpg' if e.get('foto') else 'mp4'}"
    if out.exists() and out.stat().st_mtime > Path(__file__).stat().st_mtime:
        return out.name
    if e.get("foto"):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(e["src"]), "-vf", f"scale=-2:{ALTO}",
                        "-q:v", "2", str(out)], check=True)
    else:
        dur = e["t1"] - e["t0"] + 0.5
        crop = f"crop=1080:{ALTO}:'min(max(iw*{e['foco']}-540,0),iw-1080)':0"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{e['desde']:.3f}", "-i", str(e["src"]),
                        "-t", f"{dur:.3f}", "-an", "-vf", f"scale=-2:{ALTO}:flags=lanczos,{crop}{(',' + e['vf']) if e.get('vf') else ''},fps={FPS},format=yuv420p",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-colorspace", "bt709", str(out)], check=True)
    return out.name


def main():
    W = json.load(open(AQUI / "palabras.json"))
    enc = json.load(open(AQUI / "encuadre.json"))
    dur = enc["dur"]
    errores, avisos = [], []
    inicios = {round(w["t"], 2) for w in W}
    recursos = []
    for i, e in enumerate(ESCENAS):
        d = e["t1"] - e["t0"]
        if not 1.2 <= d <= 3.0:
            errores.append(f"escena {i} ({e['t0']}): dura {d:.2f} s (1,2-3)")
        if round(e["t0"], 2) not in inicios:
            errores.append(f"escena {i}: {e['t0']} no es el arranque de una palabra")
        if not e.get("que_se_ve"):
            errores.append(f"escena {i}: falta que_se_ve")
        if e.get("foto") and not 64 <= e["pan"] <= 145:
            errores.append(f"escena {i}: paneo {e['pan']} px/s fuera de 64-145")
        r = dict(tipo="escena", t0=e["t0"], t1=e["t1"], src="media/" + cortar(i, e), foto=bool(e.get("foto")),
                 que_se_ve=e["que_se_ve"])
        if e.get("foto"):
            r.update(pan=e["pan"], x0=e["x0"])
        recursos.append(r)
    # ritmo y tope
    tot = sum(e["t1"] - e["t0"] for e in ESCENAS)
    por_min = len(ESCENAS) / (dur / 60)
    fin_cara = dur - max(e["t1"] for e in ESCENAS)
    peor = 0.0
    for k in range(0, int((dur - 30) * 10) + 1):
        a = k / 10
        peor = max(peor, sum(max(0, min(e["t1"], a + 30) - max(e["t0"], a)) for e in ESCENAS) / 30)
    print(f"escenas: {len(ESCENAS)} ({por_min:.1f}/min), {tot:.1f} s = {100 * tot / dur:.1f} % del video, peor tramo de "
          f"30 s {100 * peor:.1f} %, últimos {fin_cara:.1f} s solo cara")
    if not 8 <= por_min <= 10.5:
        errores.append(f"{por_min:.1f} escenas por minuto (8-10)")
    if tot / dur > 0.45 or peor > 0.45:
        errores.append("pasa el tope de 45 %")
    if not 10 <= fin_cara <= 15:
        errores.append(f"los últimos {fin_cara:.1f} s solo cara (10-15)")
    recursos.append(dict(tipo="titulo", **TITULO, que_se_ve="título de qué se escucha"))
    for t in TIPEOS:
        recursos.append(dict(tipo="tipeo", **t, que_se_ve="frase clave tipeada"))
    avisos += B.revisar_efectos(EFECTOS)
    palabras = [{"w": w["w"], "t": w["t"], "t1": w.get("t1", (W[k + 1]["t"] if k + 1 < len(W) else w["t"] + 0.4))}
                for k, w in enumerate(W)]
    datos = {"n": round(dur * FPS), "fps": FPS, "fundido": FUNDIDO, "contraste": CONTRASTE, "sub_entero": True,
             "barbilla": enc["cara"]["barbilla"], "barra": BARRA,
             "palabras": palabras, "clave": CLAVE, "recursos": recursos, "efectos": [list(e) for e in EFECTOS]}
    json.dump(datos, open(AQUI / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s, {len(palabras)} palabras, {len(recursos)} recursos, {len(EFECTOS)} efectos")
    for a in avisos:
        print("AVISO", a)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
