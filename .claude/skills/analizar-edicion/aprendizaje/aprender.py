#!/usr/bin/env python3
"""La parte de la skill que aprende. Mismo patron que edicion-heras/scripts/aprender.py, adaptado a analisis.

Cada correccion de Leandro, cada error del metodo y cada arreglo del kit se anota en registro.jsonl con un `tipo`
(una etiqueta corta y estable: reusar las que ya existen, ver `tipos`). Cuando un tipo aparece en 2 analisis
distintos, o 3 veces en total, `resumen` lo marca para proponerlo como regla. La regla entra al SKILL.md solo con el
OK de Leandro; despues `regla <tipo>` lo marca como ya incorporado.

uso:
  python3 aprender.py anotar <tipo> "<que paso y que cambia>" [creador] [area]
        area: alcance | descarga | medicion | por-video | sintesis | anuncio | prueba | control | comunicacion | kit
  python3 aprender.py tipos                 los tipos que ya existen, para reusarlos
  python3 aprender.py resumen               agrupa y escribe reglas_propuestas.md
  python3 aprender.py regla <tipo>          marca el tipo como ya incorporado a la skill
  python3 aprender.py kit <raiz>            compara <raiz>/_kit_extra (y _kit, si es de antes) contra el kit de la skill
  python3 aprender.py subir <archivo> [por-formato]
        sube un script mejorado o nuevo al kit de la skill (guarda la version vieja en kit/_versiones/) y lo anota
  python3 aprender.py pendientes            al arrancar: lo aprendido que todavia no es regla y los veredictos que faltan
  python3 aprender.py arranque [largo]      antes de cada version: reglas vigentes y TODO lo pendiente, una linea cada
        una (cortada a ~200 caracteres), mas recientes primero; reemplaza releer registro.jsonl entero
  python3 aprender.py cierre <raiz> "<creador>"
        al terminar: revisa que el analisis haya dejado todo lo que la skill necesita para aprender
  python3 aprender.py fusionar <tipo_viejo> <tipo_nuevo>
        junta dos tipos que dicen lo mismo (guarda el viejo en tipo_original); lo usa la pasada de cada noche
  python3 aprender.py ya-anotado "<texto>"  busca si algo ya esta en el registro antes de anotarlo
"""
import datetime, filecmp, json, shutil, sys
from collections import defaultdict
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
APR = SK / "aprendizaje"
LOG = APR / "registro.jsonl"
PROP = APR / "reglas_propuestas.md"
KIT = SK / "kit"
AREAS = {"alcance", "descarga", "medicion", "por-video", "sintesis", "anuncio", "prueba", "control", "comunicacion", "kit"}
hoy = lambda: datetime.date.today().isoformat()


def leer():
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text().splitlines() if x.strip()]


def escribir(regs):
    LOG.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in regs))


def anotar(a):
    if len(a) < 2:
        sys.exit("uso: anotar <tipo> \"<detalle>\" [creador] [area]")
    area = a[3] if len(a) > 3 else ""
    if area and area not in AREAS:
        sys.exit(f"area desconocida: {area} (usar una de {', '.join(sorted(AREAS))})")
    r = {"fecha": hoy(), "tipo": a[0], "detalle": a[1], "creador": a[2] if len(a) > 2 else "", "area": area,
         "ya_es_regla": False}
    with open(LOG, "a") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    previas = [x for x in leer() if x["tipo"] == a[0]]
    print(f"anotado: {a[0]} ({len(previas)} en total)")


def tipos(_):
    por = defaultdict(list)
    for r in leer():
        por[r["tipo"]].append(r)
    for t, rs in sorted(por.items(), key=lambda x: (x[1][0].get("area", ""), x[0])):
        regla = " [ya es regla]" if any(r.get("ya_es_regla") for r in rs) else ""
        print(f"  {rs[0].get('area', ''):13} {t:40} {len(rs)}{regla}")


def resumen(_):
    regs = leer()
    if not regs:
        print("sin anotaciones"); return
    por = defaultdict(list)
    for r in regs:
        por[r["tipo"]].append(r)
    L = ["# Reglas propuestas", "",
         "Se repiten en 2 analisis distintos o 3 veces. Entran al SKILL.md solo con el OK de Leandro; despues:",
         "`python3 aprender.py regla <tipo>`.", ""]
    n = 0
    print(f"{len(regs)} anotaciones, {len(por)} tipos")
    for t, rs in sorted(por.items(), key=lambda x: -len(x[1])):
        creadores = sorted({r["creador"].strip().lower() for r in rs if r.get("creador")})
        ya = any(r.get("ya_es_regla") for r in rs)
        # los veredictos y los arreglos del kit son historia, no reglas para proponer
        historia = t.startswith("veredicto-") or rs[0].get("area") == "kit"
        proponer = not ya and not historia and (len(creadores) >= 2 or len(rs) >= 3)
        print(f"  {len(rs):3}  {t:40} {len(creadores)} creadores  {'PROPONER REGLA' if proponer else ''}")
        if proponer:
            n += 1
            L.append(f"## {t} ({len(rs)} veces: {', '.join(creadores) or 'sin creador'})")
            L += [f"- {r['fecha']} {r.get('creador', '')}: {r['detalle']}" for r in rs[:8]] + [""]
    if not n:
        L.append("Nada para proponer por ahora.")
    PROP.write_text("\n".join(L) + "\n")
    print(f"{n} para proponer; detalle en {PROP}")


def regla(a):
    regs = leer()
    k = 0
    for r in regs:
        if r["tipo"] == a[0]:
            r["ya_es_regla"], k = True, k + 1
    escribir(regs)
    print(f"{a[0]}: {k} anotaciones marcadas como regla")


def scripts(d):
    return {p.name: p for p in Path(d).iterdir() if p.is_file() and not p.name.startswith(".")} if Path(d).is_dir() else {}


def kit(a):
    raiz = Path(a[0]).expanduser()
    nuestro = {**scripts(KIT / "por-formato"), **scripts(KIT)}
    hubo = False
    for sub in ("_kit_extra", "_kit"):
        for nombre, p in sorted(scripts(raiz / sub).items()):
            if p.suffix in (".log", ".json", ".txt", ".jpg", ".png"):
                continue
            if nombre not in nuestro:
                print(f"  NUEVO     {sub}/{nombre}"); hubo = True
            elif not filecmp.cmp(p, nuestro[nombre], shallow=False):
                if p.stat().st_mtime <= nuestro[nombre].stat().st_mtime:
                    continue  # copia vieja de un analisis anterior: el de la skill es mas nuevo
                print(f"  CAMBIADO  {sub}/{nombre}   (diff \"{p}\" \"{nuestro[nombre]}\")"); hubo = True
    if not hubo:
        print("  el analisis no agrego ni cambio scripts")
    else:
        print("Si es general (sirve para otro creador) y anduvo: aprender.py subir <archivo> [por-formato]")


def subir(a):
    src = Path(a[0]).expanduser()
    dst_dir = KIT / "por-formato" if len(a) > 1 and a[1] == "por-formato" else KIT
    dst = dst_dir / src.name
    if dst.exists():
        ver = KIT / "_versiones"; ver.mkdir(exist_ok=True)
        shutil.copy2(dst, ver / f"{src.stem}.{hoy()}{src.suffix}")
    shutil.copy2(src, dst)
    crea = "subido" if not (KIT / "_versiones" / f"{src.stem}.{hoy()}{src.suffix}").exists() else "actualizado"
    with open(LOG, "a") as f:
        f.write(json.dumps({"fecha": hoy(), "tipo": f"kit-{src.stem}", "detalle": f"{crea} desde {src}",
                            "creador": "", "area": "kit", "ya_es_regla": True}, ensure_ascii=False) + "\n")
    print(f"{crea}: {dst}")


def pendientes(_):
    regs = [r for r in leer() if not r.get("ya_es_regla") and not r["tipo"].startswith("veredicto-")
            and r.get("area") != "kit"]
    print(f"{len(regs)} cosas aprendidas que todavia no son regla:")
    for r in regs:
        print(f"  {r['fecha']} {r.get('area', ''):12} {r['tipo']}: {r['detalle'][:140]}")
    est = APR / "estilos.md"
    if est.exists():
        sin = [l.split("|")[1].strip() for l in est.read_text().splitlines()
               if l.startswith("|") and "sin veredicto" in l.lower()]
        if sin:
            print("sin veredicto: " + ", ".join(sin))


def corto(txt, n):
    """Corta a ~n caracteres: en el fin de una frase si queda cerca, si no en el ultimo espacio, con '...'."""
    t = " ".join(str(txt).split())
    if len(t) <= n:
        return t
    cab = t[:n + 1]
    fin = max(cab.rfind(". "), cab.rfind("; "))
    if fin >= n * 0.7:
        return cab[:fin + 1]
    return cab[:cab.rfind(" ")].rstrip(",;:(") + "..."


def arranque(a):
    """Antes de cada version: lo aprendido en corto, en vez de releer registro.jsonl entero (03/10/26, ahorro de tokens).
    Reglas vigentes en una linea cada una y TODAS las anotaciones que todavia no son regla (correcciones, errores del
    metodo, avisos del kit, veredictos), una linea cada una, mas recientes primero. a[0] opcional: largo del corte (200)."""
    largo = int(a[0]) if a and a[0].isdigit() else 200
    regs = leer()
    por = defaultdict(list)
    for r in regs:
        por[r["tipo"]].append(r)
    # reglas: tipos ya incorporados; los veredictos y los arreglos del kit son historia, no reglas
    reglas = {t: rs for t, rs in por.items() if any(r.get("ya_es_regla") for r in rs)
              and not t.startswith("veredicto-") and rs[0].get("area") != "kit"}
    pend = [(i, r) for i, r in enumerate(regs) if not r.get("ya_es_regla")]
    print("ARRANQUE: lo aprendido en corto (reemplaza releer registro.jsonl entero antes de cada version).")
    print('Una anotacion completa: aprender.py ya-anotado "<palabras>". referencia/control.md se sigue leyendo entera.')
    print(f"\nREGLAS VIGENTES ({len(reglas)}; el texto entero esta en SKILL.md y referencia/control.md)")
    area_ant = None
    for t, rs in sorted(reglas.items(), key=lambda x: (x[1][0].get("area", ""), x[0])):
        area = rs[0].get("area", "")
        if area != area_ant:
            print(f"{area or 'sin area'}:"); area_ant = area
        nombre = t[len(area) + 1:] if area and t.startswith(area + "-") else t
        txt = [r for r in rs if r.get("ya_es_regla")][0]["detalle"].replace("Aprobada como regla: ", "")
        print(f"  {nombre}: {corto(txt, 60)}")
    print(f"\nTODAVIA NO SON REGLA ({len(pend)}, mas recientes primero; [R] = su tipo ya es regla y volvio a pasar)")
    fecha_ant = None
    for i, r in sorted(pend, key=lambda x: (x[1].get("fecha", ""), x[0]), reverse=True):
        if r.get("fecha") != fecha_ant:
            fecha_ant = r.get("fecha"); print(f"{fecha_ant}:")
        quien = f" ({r['creador']})" if r.get("creador") else ""
        marca = " [R]" if r["tipo"] in reglas else ""
        print(f"  {r['tipo']}{quien}{marca}: {corto(r['detalle'], largo)}")
    est = APR / "estilos.md"
    if est.exists():
        sin = [l.split("|")[1].strip() for l in est.read_text().splitlines()
               if l.startswith("|") and "sin veredicto" in l.lower()]
        if sin:
            print("\nsin veredicto: " + ", ".join(sin))


def cierre(a):
    if len(a) < 2:
        sys.exit("uso: cierre <raiz> \"<creador>\"")
    raiz, creador = Path(a[0]).expanduser(), a[1]
    A = raiz / "_analisis"
    vids = [p for p in (raiz / "videos").glob("*") if p.suffix.lower() in (".mp4", ".mov")]
    medidos = [d for d in (A / "medidas").glob("*") if (d / "volumen.json").exists()]
    jsons = list((A / "por_video").glob("*.json"))
    doc = next(iter(sorted(raiz.glob("*ANALISIS*.md"))), None)   # con o sin fecha adelante (AAAA-MM-DD ANALISIS ...)
    texto = doc.read_text() if doc else ""
    banco = (APR / "numeros.csv").read_text() if (APR / "numeros.csv").exists() else ""
    regs = [r for r in leer() if r.get("creador", "").lower() == creador.lower()]
    chequeos = [
        (f"{len(medidos)} de {len(vids)} videos medidos", len(vids) > 0 and len(medidos) >= len(vids)),
        (f"{len(jsons)} JSON por video en por_video/", len(jsons) >= max(1, len(vids))),
        ("documento ANALISIS en la raiz", doc is not None),
        ("el ANALISIS tiene 'Notas del método'", "notas del m" in texto.lower()),
        ("el ANALISIS tiene 'Números para comparar'", "meros para comparar" in texto.lower()),
        (f"{creador} en el banco (numeros.py --guardar)", f"\n{creador}," in banco),
        (f"{creador} en estilos.md", creador.lower() in (APR / "estilos.md").read_text().lower()),
        (f"{len(regs)} anotaciones de {creador} en el registro", len(regs) > 0),
    ]
    for que, ok in chequeos:
        print(f"  {'ok ' if ok else 'FALTA'}  {que}")
    print()
    kit([str(raiz)])
    resumen([])
    faltan = sum(1 for _, ok in chequeos if not ok)
    print(f"\n{'Cierre completo.' if not faltan else f'Faltan {faltan} cosas: el analisis no esta cerrado.'}")


def fusionar(a):
    if len(a) < 2:
        sys.exit("uso: fusionar <tipo_viejo> <tipo_nuevo>")
    regs = leer()
    k = 0
    for r in regs:
        if r["tipo"] == a[0]:
            r.setdefault("tipo_original", a[0])
            r["tipo"], k = a[1], k + 1
    if not k:
        sys.exit(f"no hay anotaciones con tipo {a[0]}")
    escribir(regs)
    print(f"{a[0]} -> {a[1]}: {k} anotaciones ({sum(1 for r in regs if r['tipo'] == a[1])} en total)")


def ya_anotado(a):
    if not a:
        sys.exit("uso: ya-anotado \"<texto>\"")
    pal = {w for w in a[0].lower().split() if len(w) > 4}
    hits = []
    for r in leer():
        d = (r["tipo"] + " " + r["detalle"]).lower()
        n = sum(1 for w in pal if w in d)
        if n:
            hits.append((n, r))
    for n, r in sorted(hits, key=lambda x: -x[0])[:5]:
        print(f"  {n:2} {r['fecha']} {r['tipo']}: {r['detalle'][:120]}")
    if not hits:
        print("nada parecido")


if __name__ == "__main__":
    ops = {"anotar": anotar, "tipos": tipos, "resumen": resumen, "regla": regla, "kit": kit, "subir": subir,
           "pendientes": pendientes, "arranque": arranque, "cierre": cierre,
           "fusionar": fusionar, "ya-anotado": ya_anotado}
    if len(sys.argv) < 2 or sys.argv[1] not in ops:
        print(__doc__); sys.exit(1)
    ops[sys.argv[1]](sys.argv[2:])
