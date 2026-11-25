#!/usr/bin/env python3
"""Paquete de Premiere listo para mandar: premiere/<BASE> <VERSION> - paquete Premiere/ (+ .zip al lado).
Antes: mezcla.py (mp4 final + tmp/voz_mezcla.wav + tmp/musica_mezcla.wav) y armar_xml.py (premiere/<SECUENCIA>.xml).
1. copia a medios/ cada archivo que usa el .xml (crudo, voz, clips, PNG de capas/, música, mp4 final) con `cp -c`
   (clon APFS: no ocupa lugar en el mismo disco) y reescribe los pathurl del .xml a medios/
2. completar_paquete.py: persona recortada (.mov ProRes 4444 con alfa), subtítulos PNG, voz y música procesadas
3. .srt, LEEME.txt y zip sin comprimir (zip -0: los medios ya vienen comprimidos)
~/.local/share/demucs-venv/bin/python -B empaquetar.py [--pisar] [--sin-zip] [--control n n n]
  --pisar      borra y rehace el paquete y el zip de esta versión si ya existen
  --control    cuadros de salida para control_capas.jpg (mp4 | capas del paquete | diferencia); ej. --control 300 1900"""
import re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import quote, unquote

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import comun as K

PAQ = K.PAQUETE
MED = PAQ / "medios"
ORIG = K.PREMIERE / f"{K.SECUENCIA}.xml"
SRT = K.PREMIERE / f"{K.SECUENCIA}.srt"
XML = PAQ / ORIG.name
ZIP = PAQ.with_name(PAQ.name + ".zip")
PISAR, ZIPEAR = "--pisar" in sys.argv, "--sin-zip" not in sys.argv
CONTROL = sys.argv[sys.argv.index("--control") + 1:] if "--control" in sys.argv else []

LEEME = """{CLIENTE_M} - {TEMA_M} {VERSION} - PAQUETE PARA PREMIERE

CÓMO IMPORTARLO
1. Copiá esta carpeta entera (con "medios" adentro).
2. Premiere > Archivo > Importar > "{XML}".
   Crea la secuencia ({W}x{H}, {FPS} cps, {DUR} s).
3. En otra compu SIEMPRE va a pedir "Vincular medios" (el .xml guarda rutas fijas de la Mac donde se armó; FCP7 XML
   no admite rutas relativas). Hacé: Buscar > entrá a la carpeta "medios" de este paquete > elegí el archivo que
   pide > Aceptar. Dejando marcada la opción de vincular los demás automáticamente, el resto lo encuentra solo.

QUÉ ES CADA PISTA (de abajo hacia arriba, igual que el render)
V1     Cámara cortada en las {PIEZAS} piezas (enlazada con A1). Los cortes se alargan con Ripple/Rolling.
V2-V{VF}  Fotos (PNG transparentes ya ubicados) y clips de b-roll (con escala y posición en Movimiento).
V{VP}     "{CLIENTE} recortado": la persona encima de las fotos de arriba (clip, foto chica, racimo), solo en esos tramos.
       Así queda la cabeza delante de la foto, como en el video.
V{VS}     Subtítulos con el aspecto exacto del video: un PNG por bloque (SF Pro Semibold, blanco, borde negro de 3 px).
V{VR}    El mp4 final, APAGADO (referencia). Para compararlo: clic derecho > Habilitar.

A1     Voz original con los cortes (editable).
A2     Música desde el segundo {DESDE} (editable).
A3     Audio del mp4 final, apagado.
A4     "Voz procesada (como el mp4)": con compresor y nivel de la mezcla. Apagada.
A5     "Musica con ducking (como el mp4)": con EQ, fundidos y baja mientras habla. Apagada.

SONIDO
Para que suene como el mp4, usá las procesadas: habilitá A4 y A5 (clic derecho > Habilitar) y apagá A1 y A2.
Si cambiás cortes, usá A1 (las procesadas son de este corte y no se mueven con él).
Lo único que falta en las procesadas es el limitador final: Limitador fuerte a -1 dB en la pista Master.

SUBTÍTULOS
- V{VS} es la versión que se ve igual. Para cambiar un texto: el .srt es la alternativa editable
  (Archivo > Importar > el .srt y arrastrarlo a la secuencia; apagá V{VS} si lo usás).
- Fuente: SF Pro (Semibold). En Mac ya viene. En Windows: se baja gratis de developer.apple.com/fonts
  (la licencia de Apple no permite copiarla en el paquete).

LO QUE PUEDE PASAR
- Si en V{VP} el borde de la persona se ve con halo claro u oscuro: clic derecho en el .mov > Modificar > Interpretar
  material > Canal alfa > probá marcar/desmarcar "Alfa premultiplicado". (Está guardado como alfa directo.)
- Si cambiás un corte de V1 en un tramo con foto arriba, V{VP} deja de coincidir ahí: borrá ese trozo de V{VP}.
- Posición de los clips: si uno queda corrido, va arriba, centrado (lugar "clip" del plan).
- Mover una foto: Posición. Cambiarla: Alt + arrastrar la foto nueva sobre la vieja.
- Cada corte cae en un cuadro. En el mp4 el audio estaba cortado más fino: hasta 16 ms de diferencia por corte en A1.
- Si el crudo aparece acostado: clips de V1 > Controles de efectos > Movimiento > Rotación 90°.
"""


def clonar(src, dest):
    """cp -c (clon APFS); si no se puede (otro disco), copia normal."""
    if subprocess.run(["cp", "-c", str(src), str(dest)], capture_output=True).returncode:
        shutil.copy2(src, dest)


def main():
    if not ORIG.exists():
        raise SystemExit(f"falta {ORIG}: corré armar_xml.py")
    for p in (PAQ, ZIP):
        if p.exists():
            if not PISAR:
                raise SystemExit(f"ya existe {p.name}: pasá --pisar para rehacerlo")
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    MED.mkdir(parents=True)
    s = ORIG.read_text(encoding="utf-8")
    # 1. medios: cada pathurl distinto -> medios/<nombre>; mismo nombre de dos fuentes distintas -> "2 <nombre>"
    destinos = {}
    for u in dict.fromkeys(re.findall(r"<pathurl>file://localhost(.*?)</pathurl>", s)):
        src = Path(unquote(u))
        assert src.exists(), f"el xml usa un archivo que no existe: {src}"
        dest, k = MED / src.name, 2
        while dest in destinos.values():
            dest, k = MED / f"{k} {src.name}", k + 1
        clonar(src.resolve(), dest)
        destinos[u] = dest
    s = re.sub(r"<pathurl>file://localhost(.*?)</pathurl>",
               lambda m: f"<pathurl>file://localhost{quote(str(destinos[m.group(1)]))}</pathurl>", s)
    XML.write_text(s, encoding="utf-8")
    print(len(destinos), "medios copiados a", MED)
    # 2. persona recortada, subtítulos PNG, audio procesado (reescribe XML)
    subprocess.run([sys.executable, "-B", str(K.AQUI / "completar_paquete.py"), str(XML)] + CONTROL, check=True,
                   cwd=K.AQUI)
    # 3. srt, LEEME, zip
    if SRT.exists():
        shutil.copyfile(SRT, PAQ / SRT.name)
    x = XML.read_text(encoding="utf-8")
    pistas_v = x[x.index("<media><video><format>"):x.index("</video><audio><format>")].count("<track>")   # V1 + fotos + persona + subs + ref
    import linea as L
    PAQ.joinpath("LEEME.txt").write_text(LEEME.format(
        CLIENTE_M=K.C.CLIENTE.upper(), TEMA_M=K.C.TEMA.upper(), VERSION=K.C.VERSION, XML=XML.name, W=K.W, H=K.H,
        FPS=f"{K.FPS:.3f}".rstrip("0").rstrip(".").replace(".", ","), DUR=f"{L.N / K.FPS:.3f}".replace(".", ","),
        PIEZAS=len(L.PIEZAS), VF=pistas_v - 3, VP=pistas_v - 2, VS=pistas_v - 1, VR=pistas_v, CLIENTE=K.C.CLIENTE,
        DESDE=f"{K.MUSICA_DESDE:g}".replace(".", ",")), encoding="utf-8")
    if ZIPEAR:
        subprocess.run(["zip", "-0", "-r", "-q", str(ZIP), PAQ.name, "-x", "*.DS_Store"], cwd=PAQ.parent, check=True)
        print("zip:", ZIP, f"{ZIP.stat().st_size / 2 ** 30:.2f} GB")
    print("paquete:", PAQ)


if __name__ == "__main__":
    main()
