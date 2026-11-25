#!/usr/bin/env python3
"""Base común de todos los estilos (19/10/26): lo que hoy está copiado en 8 skills, en un solo lugar.
Sale de `piezas/LISTA_COMUN.md` (a) y (c). Un estilo nuevo lo importa en vez de copiar código de otra skill.

    import sys, pathlib; sys.path.insert(0, str(pathlib.Path.home() / ".claude/skills/analizar-edicion/base"))
    import comun as B
    crudo = B.sdr(crudo, carpeta / "crudo_sdr.mov")    # HDR del iPhone -> SDR bt709 (si no es HDR, devuelve el mismo)
    B.voz(crudo_o_wav, carpeta / "voz.wav")             # highpass 80, compresor 3:1 a -24 dB, loudnorm -14
    B.exportar(mudo_mp4, mezcla_wav, salida_mp4)        # nivela a -14, etiqueta bt709 rango tv, AAC 256k, copia celular
    B.controlar(salida_mp4)                             # tarjeta verde/roja; False si algo falla

CLI:  comun.py info CRUDO | sdr CRUDO SALIDA | voz ENTRADA SALIDA | nivelar WAV SALIDA | exportar MUDO AUDIO SALIDA
      comun.py controlar MP4 [--fps 30] [--tramo] [--voz V.wav --musica M.wav] [--carpeta C]   (código 1 si falla)
      --formato 16x9 en exportar, celular y controlar: YouTube horizontal (1920x1080, copia del celular 1280x720,
      cortes con edicion-youtube/control_cortes.py vía --cortes-yt T). Sin --formato, todo vertical como siempre.
Antes de lo pesado: `python3 ~/Claude-bases/kit-cortes/regulador.py estado` y `esperar`.
"""
from __future__ import annotations

import json, re, subprocess, sys
from pathlib import Path

CASA = Path.home()
MUSICA = CASA / "Claude-bases/musica-sin-copyright/musica.py"
CHEQUEAR = CASA / "Claude-bases/kit-cortes/chequear_cortes.py"
PY = CASA / ".local/share/demucs-venv/bin/python"

# valores de la base (LISTA_COMUN a); un estilo los cambia solo si el creador cae fuera, y anota por qué
VOZ = "highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-14:TP=-1.5:LRA=7"
LUFS = (-15.0, -13.0)
PICO = -1.0
ETIQ = ["-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
VUI = "h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"
HDR = ("arib-std-b67", "smpte2084")
# formato de salida (19/10/26): por defecto el vertical de siempre; "16x9" para YouTube horizontal (plantilla-16x9)
FORMATOS = {"9x16": {"tam": ("1080", "1920"), "celular": "720:1280", "brillo": "64:114"},
            "16x9": {"tam": ("1920", "1080"), "celular": "1280:720", "brillo": "114:64"}}
SFX = CASA / ".claude/skills/edicion-tiago/remotion/public/sfx"
SFX_MEDIDAS = CASA / ".claude/skills/edicion-tiago/remotion/src/sonido_medidas.json"
# pico de cada tipo de efecto en dBFS (v2_sonido_total.py de Tiago, aprobado): 8-10 dB bajo la voz salvo el boom
NIVEL_SFX = {"impacto_grave": -3.8, "sub_final": -3.8, "impacto": -11, "pop": -11, "nota": -13, "ding": -15,
             "clic": -18, "whoosh": -21, "brillo": -22, "tecleo": -22, "riser": -21}


def sh(cmd: list) -> str:
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, check=True).stdout


def ff(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *[str(a) for a in args]], check=True)


def info(video) -> dict:
    """color_transfer, pix_fmt, rotation, ancho, alto, fps y duración del primer video."""
    s = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=codec_name,width,height,r_frame_rate,pix_fmt,color_range,color_space,color_transfer,"
            "color_primaries:stream_side_data=rotation:format=duration", "-of", "default=nw=1", video])
    d = dict(x.split("=", 1) for x in s.split("\n") if "=" in x)
    n, m = d.get("r_frame_rate", "0/1").split("/")
    d["fps"] = round(float(n) / float(m or 1), 3)
    d["hdr"] = d.get("color_transfer", "") in HDR
    return d


def filtro_sdr(d: dict) -> str:
    """El bloque HDR de edicion-casaubon/scripts/base.py (17/10/26): VideoToolbox pasa HLG/PQ a SDR bt709 como lo muestra
    el iPhone; con VideoToolbox ffmpeg no endereza solo, así que la rotación va a mano."""
    baja = "p010le" if "10" in d.get("pix_fmt", "") else "nv12"
    rot = {"-90": ",transpose=clock", "90": ",transpose=cclock", "180": ",hflip,vflip", "-180": ",hflip,vflip"}.get(
        d.get("rotation", "0").split(".")[0], "")
    return "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=" + baja + rot


def sdr(crudo, salida) -> Path:
    """Si el crudo es HDR, lo deja en SDR bt709 (ProRes 422 HQ, con el audio tal cual) y devuelve la salida.
    Si no, devuelve el crudo sin tocarlo."""
    crudo, salida = Path(crudo), Path(salida)
    d = info(crudo)
    if not d["hdr"]:
        print(f"crudo SDR ({d.get('color_transfer', '?')}): sin convertir")
        return crudo
    if salida.exists() and salida.stat().st_mtime > crudo.stat().st_mtime:
        return salida
    print(f"crudo HDR ({d['color_transfer']}): pasado a SDR BT.709 con VideoToolbox")
    salida.parent.mkdir(parents=True, exist_ok=True)
    # el giro va en el filtro: la entrada se marca sin rotación (-display_rotation 0) para que la salida no la herede
    # y el reproductor no lo gire de nuevo (prueba 19/10: salía acostado)
    ff("-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld", "-noautorotate",
       "-display_rotation:v:0", 0, "-i", crudo,
       "-vf", filtro_sdr(d) + ",format=yuv422p10le", "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "prores_videotoolbox",
       "-profile:v", "hq", *ETIQ, "-c:a", "copy", salida)
    return salida


def voz(entrada, salida, sr: int = 48000) -> Path:
    """Cadena de voz de la base (la del motor Heras): highpass 80, compresor 3:1 a -24 dB, loudnorm -14 / -1,5 / LRA 7.
    Nunca reducción de ruido + compuerta (Loidi v6: "se escucha peor")."""
    ff("-i", entrada, "-map", "0:a:0", "-af", VOZ, "-ar", sr, "-ac", 2, salida)
    return Path(salida)


def nivelar(entrada, salida, objetivo: float = -14.0) -> tuple[float, float]:
    """Mezcla final de la base (v2_mezcla_tramo.py de Tiago, sin lo propio del estilo): ganancia lineal a -14 LUFS y
    `alimiter 0.79` solo si el pico pasaría -1,5 dBTP, hasta 5 vueltas. Nunca loudnorm dinámico: aplasta los picos y
    rompe la jerarquía contra la voz. Devuelve (LUFS, pico) de la salida."""
    i0, p0 = sonoridad(entrada)
    g = objetivo - i0
    limita = p0 + g > -1.5
    lim = ",alimiter=limit=0.79:attack=1:release=60:level=disabled"
    for _ in range(5):  # el limitador se come ~40 % de cada subida: se corrige la ganancia
        ff("-i", entrada, "-map", "0:a:0", "-af", f"volume={g:.2f}dB" + (lim if limita else "") + ",aresample=48000",
           "-c:a", "pcm_s24le", salida)
        i, p = sonoridad(salida)
        if not limita or abs(i - objetivo) <= 0.1:
            break
        g += 1.6 * (objetivo - i)
    print(f"nivelado: {i0:.1f} -> {i:.1f} LUFS, pico {p:.1f} dBTP ({g:+.1f} dB" + (", limitador" if limita else "") + ")")
    return i, p


def nivel_sfx(nombre: str) -> float:
    return NIVEL_SFX.get(nombre, NIVEL_SFX.get(nombre.split("_")[0], -18.0))


def revisar_efectos(efectos: list) -> list[str]:
    """LISTA_COMUN b5: cada sonido 5 veces como mucho, nunca dos iguales seguidos ni el mismo en menos de 10 s."""
    avisos, ult, cuenta = [], {}, {}
    orden = sorted(efectos, key=lambda e: e[0])
    for k, (t, n, *_) in enumerate(orden):
        cuenta[n] = cuenta.get(n, 0) + 1
        if k and orden[k - 1][1] == n:
            avisos.append(f"{n} dos veces seguidas ({orden[k - 1][0]:.1f} y {t:.1f} s)")
        elif n in ult and t - ult[n] < 10:
            avisos.append(f"{n} repetido a {t - ult[n]:.1f} s ({t:.1f} s)")
        ult[n] = t
    avisos += [f"{n} {c} veces (máximo 5)" for n, c in cuenta.items() if c > 5]
    return avisos


def mezclar(voz_wav, salida, musica_wav=None, efectos: list | None = None) -> Path:
    """Voz + música (la del motor, ya con ducking) + efectos del banco de Tiago, y nivelar() a -14.
    efectos: [(segundo, nombre, db_pico opcional)]; el pico del efecto cae en ese segundo (LISTA_COMUN a6).
    Necesita numpy y soundfile (correr con ~/.local/share/demucs-venv/bin/python)."""
    import numpy as np
    import soundfile as sf
    sr = 48000

    def leer(x):
        tmp = Path(salida).with_suffix(".tmp.wav")
        ff("-i", x, "-ac", 2, "-ar", sr, "-c:a", "pcm_f32le", tmp)
        a, _ = sf.read(tmp, dtype="float32", always_2d=True)
        tmp.unlink()
        return a

    mez = leer(voz_wav)
    if musica_wav:
        m = leer(musica_wav)[: len(mez)]
        mez[: len(m)] += m
    med = json.load(open(SFX_MEDIDAS))["sfx"] if efectos else {}
    for e in efectos or []:
        t, n = e[0], e[1]
        db = e[2] if len(e) > 2 else nivel_sfx(n)
        x = leer(next(SFX.glob(n + ".*")))
        x *= 10 ** ((db - med[n]["pico_db"]) / 20)
        ini = int(round((t - med[n]["pico_s"]) * sr))
        a, b = max(0, ini), min(len(mez), ini + len(x))
        if b > a:
            mez[a:b] += x[a - ini: b - ini]
    for aviso in revisar_efectos(efectos or []):
        print("AVISO efectos:", aviso)
    crudo = Path(salida).with_suffix(".suma.wav")
    sf.write(crudo, mez, sr, subtype="FLOAT")
    nivelar(crudo, salida)
    crudo.unlink()
    return Path(salida)


def celular(salida, formato: str = "9x16") -> Path:
    """Copia liviana (render.sh paso 6): 720x1280 (16x9: 1280x720), ~28 MB, tope 2 Mbps, en 'para ver en el celular/'.
    En 16x9 el piso es 300 kbps (un video largo de YouTube daría una tasa negativa)."""
    salida = Path(salida)
    cel = salida.parent / "para ver en el celular"
    cel.mkdir(exist_ok=True)
    dur = max(1, int(float(info(salida).get("duration", 1))))
    vb = min(2000, 220000 // dur - 128)
    if formato != "9x16":
        vb = max(300, vb)
    dest = cel / f"{salida.stem} (celular).mp4"
    ff("-i", salida, "-vf", "scale=" + FORMATOS[formato]["celular"], "-c:v", "libx264", "-b:v", f"{vb}k", "-pix_fmt", "yuv420p", *ETIQ,
       "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dest)
    return dest


def exportar(mudo, audio, salida, con_celular: bool = True, ya_nivelado: bool = False, formato: str = "9x16") -> Path:
    """render.sh paso 5: imagen copiada con bt709 rango tv en el h264 (VUI) y en el contenedor + audio AAC 256k 48 kHz.
    Si la imagen no es h264 (ProRes de Premiere, etc.), se codifica libx264 crf 16 yuv420p. El audio pasa antes por
    nivelar() salvo ya_nivelado=True (un tramo suelto se nivela sobre el video entero, no solo)."""
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    if not ya_nivelado:
        niv = salida.with_name(salida.stem + ".mezcla.wav")
        nivelar(audio, niv)
        audio = niv
    if info(mudo).get("codec_name") == "h264":
        vid = ["-c:v", "copy", "-bsf:v", VUI]
    else:
        vid = ["-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p"]
    ff("-i", mudo, "-i", audio, "-map", "0:v:0", "-map", "1:a:0", *vid, *ETIQ, "-c:a", "aac", "-b:a", "256k",
       "-ar", 48000, "-shortest", "-movflags", "+faststart", salida)
    if con_celular:
        celular(salida, formato)
    return salida


def sonoridad(mp4) -> tuple[float, float]:
    s = subprocess.run(["ffmpeg", "-nostdin", "-i", str(mp4), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    s = s[s.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+)", s).group(1))
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf)", s).group(1)
    return i, float("-inf") if p == "-inf" else float(p)


def brillo_final(mp4, formato: str = "9x16") -> float:
    """brillo medio (0-1) del último cuadro: un final casi negro es un micro error (LISTA_COMUN b4)."""
    x = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-sseof", "-0.1", "-i", str(mp4), "-vf",
                        "scale=" + FORMATOS[formato]["brillo"] + ",format=gray", "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
    return sum(x) / (255 * len(x)) if x else 0.0


# ---------------------------------------------------------------- cortes de toma
# De edicion-casaubon/scripts/control.py (08/10/26), la mejor combinación de kit-cortes/chequear_cortes.py: --piezas,
# --voz, --texto y --fuente (lo único que ve una palabra comida sin silencio). C = carpeta del estilo dentro de la
# carpeta de trabajo de Heras (C.parent tiene salida/cortes.txt y crudo/); en C: palabras.json, voz.wav. Deja C/cortes/.
PAD = 3.0   # segundos de crudo a cada lado de cada pieza en la fuente (la herramienta mira 2,5 s + 0,4)


def inicio_audio(p):
    """Segundos entre el arranque del archivo y el del audio (el motor lee el audio desde su primera muestra)."""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time:stream=codec_type,start_time",
                                   "-of", "json", str(p)], capture_output=True, text=True).stdout)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
    return float(a.get("start_time", 0) or 0) - float(j.get("format", {}).get("start_time", 0) or 0)


def cortes(C, video):
    """Arma piezas.json ([t en el video, desde, hasta] en la fuente), palabras_linea.json ([{w,t,f}]) y fuente_piezas.wav
    (el crudo de cada pieza con 3 s a cada lado, de cualquier cantidad de archivos) y corre chequear_cortes.py.
    Devuelve las filas de su cortes.json. Si nada cambió (corte, voz, palabras, imagen) reusa el resultado anterior."""
    import hashlib
    import numpy as np
    import soundfile as sf
    C, video = Path(C), Path(video)
    T, sal = C.parent, C / "cortes"
    W = json.load(open(C / "palabras.json"))
    ct = T / "salida/cortes.txt"
    if not ct.exists():
        raise RuntimeError("no está salida/cortes.txt del motor de Heras")
    P = []
    for l in ct.read_text().splitlines():
        m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)\s*(?:\([\d.]+\))?\s*(\S+\.\w{3,4})?", l)
        if m:
            arch = T / "crudo" / m.group(4) if m.group(4) else T / "crudo/crudo.mov"
            P.append([float(m.group(1)), float(m.group(2)), float(m.group(3)), arch if arch.exists() else T / "crudo/crudo.mov"])
    clave_in = [ct, C / "palabras.json", C / "voz.wav", C / "video.mp4", T / "tmp/voz_cruda.wav"]
    clave = hashlib.md5(("|".join(f"{p}:{p.stat().st_size}:{p.stat().st_mtime}" for p in clave_in if p.exists())
                         + CHEQUEAR.read_text()).encode()).hexdigest()
    if (sal / "clave.txt").exists() and (sal / "clave.txt").read_text() == clave and (sal / "cortes.json").exists():
        print("cortes: sin cambios desde el último control, reuso cortes/informe.md", flush=True)
        return json.load(open(sal / "cortes.json"))
    sal.mkdir(exist_ok=True)
    # cortes.txt redondea a 0,01 s: el borde exacto es el fundido de 6 ms del motor en voz_cruda.wav (el mínimo de la "V")
    vc = T / "tmp/voz_cruda.wav"
    if vc.exists():
        x, sr = sf.read(vc, dtype="float32")
        x = np.abs(x if x.ndim == 1 else x[:, 0])
        if abs(len(x) / sr - float(re.search(r"total\s+([\d.]+)", ct.read_text()).group(1))) < 0.05:
            env = np.convolve(x, np.ones(int(0.001 * sr)) / int(0.001 * sr), "same")
            for p in P[1:]:
                i0, i1 = int((p[0] - 0.008) * sr), int((p[0] + 0.008) * sr)
                if 0 < i0 < i1 < len(env):
                    p[0] = round((i0 + int(np.argmin(env[i0:i1]))) / sr, 4)
    # la fuente: cada pieza del crudo con PAD a cada lado, una detrás de otra (sirve con uno o varios archivos)
    SRF, partes, piezas, pos, ini = 48000, [], [], 0.0, {}
    for o, a, b, arch in P:
        if arch not in ini:
            ini[arch] = inicio_audio(arch)
        t0 = a - PAD + ini[arch]
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, t0):.4f}", "-t", f"{b - a + 2 * PAD + min(0.0, t0):.4f}",
                            "-i", str(arch), "-vn", "-ac", "1", "-ar", str(SRF), "-f", "f32le", "-"], capture_output=True, check=True)
        y = np.concatenate([np.zeros(int(round(-min(0.0, t0) * SRF)), np.float32), np.frombuffer(r.stdout, np.float32)])
        n = int(round((b - a + 2 * PAD) * SRF)); y = np.concatenate([y, np.zeros(max(0, n - len(y)), np.float32)])[:n]
        partes.append(y); piezas.append([o, round(pos + PAD, 4), round(pos + PAD + b - a, 4)]); pos += n / SRF
    sf.write(sal / "fuente_piezas.wav", np.concatenate(partes), SRF)
    json.dump(piezas, open(sal / "piezas.json", "w"))
    json.dump([{"w": w["w"], "t": w["t"], "f": w.get("t1", w["t"] + 0.2)} for w in W],
              open(sal / "palabras_linea.json", "w"), ensure_ascii=False)
    r = subprocess.run(["python3", str(CHEQUEAR), str(video), "--salida", str(sal), "--piezas", str(sal / "piezas.json"),
                        "--voz", str(C / "voz.wav"), "--texto", str(sal / "palabras_linea.json"),
                        "--fuente", str(sal / "fuente_piezas.wav"), "--desfase", "0"], capture_output=True, text=True)
    (sal / "salida.txt").write_text(r.stdout + r.stderr)
    if r.returncode not in (0, 1) or not (sal / "cortes.json").exists():
        raise RuntimeError(f"chequear_cortes.py falló (ver cortes/salida.txt): {r.stderr.strip().splitlines()[-1:]}")
    (sal / "clave.txt").write_text(clave)
    return json.load(open(sal / "cortes.json"))



def controlar(mp4, fps: float | None = None, tramo: bool = False, voz_wav=None, musica_wav=None, carpeta=None,
              formato: str = "9x16", cortes_yt=None) -> bool:
    """Controles de LISTA_COMUN (c) que se pueden medir solos. Imprime la tarjeta y devuelve True si todo está en verde.
    carpeta: la del estilo (C): toma voz.wav y musica_bus.wav de ahí y corre el control de cortes (cortes()).
    formato: "9x16" (por defecto, 1080x1920) o "16x9" (1920x1080). cortes_yt: carpeta T con la forma de edicion-youtube
    (plan.json, tmp/cortes.json, tmp/voz.wav): corre su control_cortes.py sobre este mp4 (código 1 = hay un ❌)."""
    mp4 = Path(mp4)
    if carpeta:
        carpeta = Path(carpeta)
        voz_wav = voz_wav or (carpeta / "voz.wav" if (carpeta / "voz.wav").exists() else None)
        musica_wav = musica_wav or (carpeta / "musica_bus.wav" if (carpeta / "musica_bus.wav").exists() else None)
    d = info(mp4)
    fila = []

    def pon(ok, que, valor):
        fila.append((ok, que, valor))

    pon(d.get("codec_name") == "h264" and d.get("pix_fmt") == "yuv420p", "h264 yuv420p",
        f"{d.get('codec_name')} {d.get('pix_fmt')}")
    an, al = FORMATOS[formato]["tam"]
    pon((d.get("width"), d.get("height")) == (an, al), f"{an}x{al}", f"{d.get('width')}x{d.get('height')}")
    etiq = {k: d.get(k) for k in ("color_range", "color_space", "color_transfer", "color_primaries")}
    pon(etiq == {"color_range": "tv", "color_space": "bt709", "color_transfer": "bt709", "color_primaries": "bt709"},
        "etiqueta bt709 rango tv", " ".join(f"{v}" for v in etiq.values()))
    if fps:
        pon(abs(d["fps"] - fps) < 0.01, f"{fps:g} cps", f"{d['fps']:g}")
    i, p = sonoridad(mp4)
    if tramo:
        pon(True, "sonoridad (tramo suelto, solo referencia)", f"{i:.1f} LUFS, pico {p:.1f}")
    else:
        pon(LUFS[0] <= i <= LUFS[1] and p <= PICO, "-15 a -13 LUFS, pico <= -1", f"{i:.1f} LUFS, pico {p:.1f}")
    b = brillo_final(mp4, formato)
    pon(b >= 0.05, "último cuadro no negro (>= 0,05)", f"{b:.2f}")
    cel = mp4.parent / "para ver en el celular" / f"{mp4.stem} (celular).mp4"
    pon(cel.exists(), "copia del celular", "está" if cel.exists() else "falta")
    for x in ([voz_wav] if voz_wav else []):
        if abs(float(info(mp4).get("duration", 0)) - float(sh(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", x]) or 0)) > 0.1:
            pon(False, "voz alineada con el video (mismo largo)", x)
    if voz_wav and musica_wav:
        r = subprocess.run([PY if PY.exists() else sys.executable, MUSICA, "medir", voz_wav, musica_wav], capture_output=True, text=True)
        txt = (r.stdout.strip().splitlines() or ["?"])[-1]
        m = re.search(r"(-?[\d.]+)\s*LU", txt)
        pon(r.returncode == 0 and m and 14 <= float(m.group(1)) <= 18, "música 14-18 LU bajo la voz", txt)
    if carpeta and (carpeta.parent / "salida/cortes.txt").exists():
        try:  # obligatorio: si no corre, no se entrega
            filas = cortes(carpeta, mp4)
            n = {k: sum(1 for m in filas if m["total"] == k) for k in ("✅", "🟡", "❌")}
            mal = [f'{m["t"]:.2f} s «{m["sale"]} | {m["entra"]}»' for m in filas if m["total"] == "❌"]
            pon(not mal, "cortes de toma sin ❌ (kit-cortes)", f'✅ {n["✅"]} · 🟡 {n["🟡"]} · ❌ {n["❌"]} '
                + "; ".join(mal[:4]) + f" -> {carpeta}/cortes/ (mirar pares_*.jpg siempre; 🟡: audio_*.jpg)")
        except Exception as e:
            pon(False, "cortes de toma (kit-cortes)", f"no corrió: {str(e)[:200]}")
    if cortes_yt:  # obligatorio en 16x9: el control de edicion-youtube sobre el render final
        T = Path(cortes_yt)
        cc = CASA / ".claude/skills/edicion-youtube/scripts/control_cortes.py"
        r = subprocess.run([PY if PY.exists() else sys.executable, cc, T, "--video", mp4.resolve()], capture_output=True,
                           text=True)
        (T / "control").mkdir(exist_ok=True)
        (T / "control/cortes_final.txt").write_text(r.stdout + r.stderr)
        res = T / "control/cortes/informe/cortes.json"
        filas = json.load(open(res)) if res.exists() and r.returncode in (0, 1) else []
        n = {k: sum(1 for m in filas if m.get("total") == k) for k in ("✅", "🟡", "❌")}
        mal = [f'{m["t"]:.2f} s' for m in filas if m.get("total") == "❌"]
        pon(r.returncode == 0, "cortes sin ❌ (control_cortes.py de edicion-youtube)",
            f'✅ {n["✅"]} · 🟡 {n["🟡"]} · ❌ {n["❌"]} ' + "; ".join(mal[:4]) + (f" (código {r.returncode})" if
            r.returncode not in (0, 1) else "") + f" -> {T}/control/cortes/informe/ (mirar pares_*.jpg siempre)")

    print(f"== control · {mp4.name}")
    for ok, que, valor in fila:
        print(f"  {'✅' if ok else '❌'} {que}: {valor}")
    todo = all(ok for ok, _, _ in fila)
    print("  -> todo en verde" if todo else "  -> NO mostrar todavía: arreglar lo rojo")
    print("  (a mano: zona.ts chequear(), tartamudeos/uniones, hojas contra la referencia, juez como lista de errores)")
    return todo


def _arg(nombre, defecto=None):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    c, a = sys.argv[1], sys.argv[2:]
    if c == "info":
        print(json.dumps(info(a[0]), indent=1, ensure_ascii=False))
    elif c == "sdr":
        print(sdr(a[0], a[1]))
    elif c == "voz":
        print(voz(a[0], a[1]))
    elif c == "exportar":
        print(exportar(a[0], a[1], a[2], formato=_arg("--formato", "9x16")))
    elif c == "nivelar":
        nivelar(a[0], a[1])
    elif c == "celular":
        print(celular(a[0], _arg("--formato", "9x16")))
    elif c == "controlar":
        f = _arg("--fps")
        sys.exit(0 if controlar(a[0], float(f) if f else None, "--tramo" in a, _arg("--voz"), _arg("--musica"),
                                _arg("--carpeta"), _arg("--formato", "9x16"), _arg("--cortes-yt")) else 1)
    else:
        sys.exit(__doc__)
