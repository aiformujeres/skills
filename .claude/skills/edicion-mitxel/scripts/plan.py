#!/usr/bin/env python3
"""Carga <proyecto>/plan.json (todo lo propio del video) y arma las rutas del proyecto. Lo usan todos los scripts.

plan.json (ver ~/.claude/skills/edicion-mitxel/ejemplo_recaida/plan.json):
  nombre       nombre del mp4 de entrega (sin .mp4), con la fecha adelante y la versión al final
  version      "v1", "v2"...
  entrega      carpeta de entrega (vacío: <proyecto>/salida)
  crudo        video de cámara (los tiempos de tmp/piezas.json son de este archivo)
  partir_caras segundos del CRUDO donde se parte una pieza en dos encuadres (si la persona se corre)
  rafagas      {"R1": {entra, sale, sonido, mundo, busquedas, imagenes}, ...}  (orden por tiempo)
               sonido: estatica (R1) | pico (R2) | bloques (R3) | riser (R4)
               busquedas: [[slug, wm|met|nasa, búsqueda, cantidad]]  (slug empieza con el id en minúscula: r1...)
               imagenes:  [[cuadros, tipo, fuente, opciones, palabra]]  (vacío: borrador automático)
  pico         id de la ráfaga pico (la música baja pico_baja_db ahí)
  quiebre      [a, b] segundos: se van los graves (b = entrada de la ráfaga de "bloques")
  final        segundo en que el pad sube y corta (la última frase)
  claves       [[palabra, segundo]] palabras en negrita cursiva (~1 cada 1,3 s)
  comparar     {"<s nuestro>": <s De4F>} para la hoja de comparación de --still (opcional)
  ajustes      {"clave_max": 11, "parpadeos": true}  (arreglos v3 de las ráfagas)
"""
import json, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PY = str(Path.home() / ".local/share/demucs-venv/bin/python")
REG = str(Path.home() / "Claude-bases/kit-cortes/regulador.py")
FPS = 30
SONIDOS = ("estatica", "pico", "bloques", "riser")


def proyecto(argv=None):
    """carpeta del proyecto: primer argumento que no empieza con --"""
    argv = sys.argv[1:] if argv is None else argv
    for a in argv:
        if not a.startswith("--"):
            return Path(a).expanduser().resolve()
    sys.exit("falta la carpeta del proyecto (la que tiene plan.json)")


def cargar(P):
    P = Path(P)
    f = P / "plan.json"
    if not f.exists():
        sys.exit(f"no está {f} (armalo con nuevo.py)")
    pl = json.loads(f.read_text())
    pl.setdefault("version", "v1")
    pl.setdefault("partir_caras", [])
    pl.setdefault("pico_baja_db", -2)
    pl.setdefault("claves", [])
    pl.setdefault("comparar", {})
    pl.setdefault("ajustes", {})
    pl["ajustes"].setdefault("clave_max", 11)
    pl["ajustes"].setdefault("parpadeos", True)
    raf = pl.get("rafagas", {})
    pl["rafagas"] = dict(sorted(raf.items(), key=lambda kv: kv[1]["entra"]))
    for rid, r in pl["rafagas"].items():
        r.setdefault("busquedas", [])
        r.setdefault("imagenes", [])
        r.setdefault("mundo", "")
    pl["_P"] = P
    pl["_entrega"] = Path(pl["entrega"]).expanduser() if pl.get("entrega") else P / "salida"
    pl["_crudo"] = Path(pl["crudo"]).expanduser() if pl.get("crudo") else None
    return pl


def tiempos(pl):
    """{"R1": (entra, sale), ...}"""
    return {rid: (float(r["entra"]), float(r["sale"])) for rid, r in pl["rafagas"].items()}


def por_sonido(pl, sonido):
    """(entra, sale) de la primera ráfaga con ese sonido; corta si falta (la música está hecha para las 4)"""
    for r in pl["rafagas"].values():
        if r.get("sonido") == sonido:
            return float(r["entra"]), float(r["sale"])
    sys.exit(f"plan.json: falta una ráfaga con sonido '{sonido}' (hacen falta {', '.join(SONIDOS)})")


def crudo_video(pl):
    """el crudo que se decodifica: el SDR de tmp/ si crudo.py lo convirtió (crudo HDR), si no el original"""
    sdr = pl["_P"] / "tmp" / "crudo_sdr.mov"
    return sdr if sdr.exists() else pl["_crudo"]


if __name__ == "__main__":
    p = cargar(proyecto())
    print(json.dumps({k: (str(v) if isinstance(v, Path) else v) for k, v in p.items() if k != "rafagas"}, ensure_ascii=False,
                     indent=1)[:2000])
    print("ráfagas:", {k: (v["entra"], v["sale"], v.get("sonido"), len(v["imagenes"])) for k, v in p["rafagas"].items()})
