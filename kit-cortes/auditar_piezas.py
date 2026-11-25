#!/usr/bin/env python3
"""Puente entre las skills de edición y chequear_cortes.py (modo a con --piezas, --fuente, --voz y --texto).

Las skills dejan la lista de piezas tal como la armaron y esto:
- si las piezas vienen de VARIOS crudos, arma una fuente única (cada crudo en su tramo útil, separados por 3 s de
  silencio) y pasa las piezas a ese tiempo: así --fuente sirve aunque el video mezcle crudos;
- corre chequear_cortes.py con todo lo que haya y devuelve su código (1 si hay algún ❌);
- con --aparte (cortes que dejan una pieza de relleno, p. ej. el tono de sala de "aire_despues"), los audita en otra
  corrida en SALIDA/aparte, para que la regla de "pieza corta = residuo" no tome el relleno por residuo.

Uso:
    python3 auditar_piezas.py VIDEO --salida DIR --piezas piezas.json [--fuente crudo] [--voz voz.wav]
                              [--texto texto.json] [--cortes-extra extra.json] [--aparte aparte.json] [--rapido]
  piezas.json: [[t_en_video, desde, hasta, "crudo"?], ...] o [{"t","desde","hasta","fuente"?}]; desde/hasta en
               tiempo del crudo (audio del crudo = cámara: las skills cortan audio e imagen del mismo archivo).
  --cortes-extra: más tiempos (s del video) a auditar junto con los de las piezas (saltos que trae el crudo).
Salida: DIR/informe.md, pares_N.jpg, audio_N.jpg, cortes.json (y DIR/aparte/... si hay --aparte). Imprime los ❌.
"""
from __future__ import annotations

import os, sys
from pathlib import Path

DPY = Path.home() / ".local/share/demucs-venv/bin/python"
try:
    import numpy as np
except ImportError:
    if DPY.exists() and Path(sys.executable).resolve() != DPY.resolve():
        os.execv(str(DPY), [str(DPY), str(Path(__file__).resolve())] + sys.argv[1:])
    raise

import argparse, json, subprocess, wave

KIT = Path(__file__).resolve().parent
CHEQ = KIT / "chequear_cortes.py"
SR = 48000
MARGEN, SEP = 3.0, 3.0


def leer_piezas(p):
    out = []
    for q in json.loads(Path(p).read_text()):
        if isinstance(q, dict):
            out.append([float(q["t"]), float(q["desde"]), float(q["hasta"]), q.get("fuente")])
        else:
            out.append([float(q[0]), float(q[1]), float(q[2]), q[3] if len(q) > 3 else None])
    return out


def audio(f, ini, dur):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{ini:.4f}", "-t", f"{dur:.4f}", "-i", str(f),
                        "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def fuente_unica(piezas, sal: Path):
    """Varios crudos -> un wav con cada crudo en su tramo útil; devuelve (wav, piezas en ese tiempo)."""
    orden = list(dict.fromkeys(q[3] for q in piezas))
    partes, off, mapa = [], 0.0, {}
    for f in orden:
        a = max(0.0, min(q[1] for q in piezas if q[3] == f) - MARGEN)
        b = max(q[2] for q in piezas if q[3] == f) + MARGEN
        x = audio(f, a, b - a)
        mapa[f] = off - a
        partes += [x, np.zeros(int(SEP * SR), np.float32)]
        off += len(x) / SR + SEP
    wav = sal / "fuente_unica.wav"
    y = np.clip(np.concatenate(partes), -1, 1)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    nuevas = [[t, d + mapa[f], h + mapa[f]] for t, d, h, f in piezas]
    (sal / "fuente_unica_mapa.json").write_text(json.dumps({str(f): round(mapa[f], 4) for f in orden}, ensure_ascii=False, indent=1))
    return wav, nuevas


def correr(video, sal: Path, piezas_json, fuente, a, cortes=None):
    sal.mkdir(parents=True, exist_ok=True)
    cmd = [str(DPY if DPY.exists() else sys.executable), str(CHEQ), str(video), "--salida", str(sal),
           "--piezas", str(piezas_json), "--fuente", str(fuente)]
    if cortes is not None:
        cj = sal / "cortes_lista.json"
        cj.write_text(json.dumps([round(c, 4) for c in cortes]))
        cmd += ["--cortes", str(cj)]
    if a.voz: cmd += ["--voz", a.voz]
    if a.texto: cmd += ["--texto", a.texto]
    if a.rapido: cmd += ["--rapido"]
    with open(sal / "chequear.log", "w") as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    filas = json.loads((sal / "cortes.json").read_text()) if (sal / "cortes.json").exists() else None
    if filas is None:
        print(f"ERROR: chequear_cortes.py no terminó (ver {sal / 'chequear.log'})")
        return 2
    n = {s: sum(1 for m in filas if m["total"] == s) for s in ("✅", "🟡", "❌")}
    print(f"{sal / 'informe.md'}: {len(filas)} cortes · ✅ {n['✅']} · 🟡 {n['🟡']} · ❌ {n['❌']}")
    for m in filas:
        if m["total"] != "✅":
            por = "; ".join(m["por"] + m["txt_por"])
            print(f"  {m['total']} corte {m['n']} en {m['t']:.3f} s ({m.get('sale', '')} | {m.get('entra', '')}): {por}")
    return rc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--salida", required=True); ap.add_argument("--piezas", required=True)
    ap.add_argument("--fuente"); ap.add_argument("--voz"); ap.add_argument("--texto")
    ap.add_argument("--cortes-extra"); ap.add_argument("--aparte"); ap.add_argument("--rapido", action="store_true")
    a = ap.parse_args()
    sal = Path(a.salida); sal.mkdir(parents=True, exist_ok=True)
    piezas = leer_piezas(a.piezas)
    for q in piezas:
        q[3] = str(Path(q[3] or a.fuente).resolve()) if (q[3] or a.fuente) else None
    if any(q[3] is None for q in piezas):
        sys.exit("ERROR: falta la fuente de alguna pieza (--fuente o 4º elemento)")
    if len({q[3] for q in piezas}) == 1:
        fuente, p3 = piezas[0][3], [q[:3] for q in piezas]
    else:
        fuente, p3 = fuente_unica(piezas, sal)
    pj = sal / "piezas_auditadas.json"
    pj.write_text(json.dumps(p3))
    extra = json.loads(Path(a.cortes_extra).read_text()) if a.cortes_extra else []
    aparte = json.loads(Path(a.aparte).read_text()) if a.aparte else []
    cortes = None
    if extra:
        cortes = sorted({round(q[0], 4) for q in p3 if q[0] > 0.01} | {round(float(t), 4) for t in extra})
    rc = correr(a.video, sal, pj, fuente, a, cortes)
    if aparte:
        rc = max(rc, correr(a.video, sal / "aparte", pj, fuente, a, [float(t) for t in aparte]))
    sys.exit(rc)


if __name__ == "__main__":
    main()
