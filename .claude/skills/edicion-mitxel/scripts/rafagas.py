#!/usr/bin/env python3
"""Arma las ráfagas: procesa cada imagen (tratar.py), escribe <P>/broll/R1..Rn/NNN.png y broll/rafagas.json, y
verifica las cuentas. Sale de broll/armar_rafagas.py de la v4 (31/10/26) con la misma lógica y el mismo orden.
uso: ~/.local/share/demucs-venv/bin/python -I rafagas.py <proyecto> [R1 R2 ...]
  - Lee plan.json: tiempos (entra/sale) e imagenes [[cuadros, tipo, fuente, opciones, palabra]] de cada ráfaga.
    tipos: img | cat (objeto de catálogo) | esp (img con espiral áurea) | blanco | estela | neg | ten | crema | negro
  - Si una ráfaga no trae imagenes, arma un BORRADOR con las claves del plan que caen adentro y las imágenes bajadas
    cuyo nombre empieza con el id (r1..., r2...) y lo deja en broll/borrador_<id>.json para revisar y pasar al plan.
  - Aplica los arreglos v3 (clave cortada a ajustes.clave_max cuadros + rellenos nuevos de 3 cuadros a lleno) y v2
    (rellenos a lleno + parpadeo crema/negro de 1 cuadro, 2 de cada 3) salvo que ajustes los apague.
  - El azar de tratar.py (grano) depende del orden: correr todas las ráfagas juntas, en orden, para repetir un video.
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import plan as PL  # noqa: E402
import tratar as T  # noqa: E402

P = PL.proyecto()
PLN = PL.cargar(P)
B = str(P / "broll")
O = os.path.join(B, "originales")
PAL = json.load(open(os.path.join(str(P), "tmp", "palabras.json")))
FPS = 30
RAF = PL.tiempos(PLN)
AJ = PLN["ajustes"]

PLAN = {}            # se llena en main() (plan.json o borrador)


def resolver(src):
    """Acepta 'slug' sin numero: toma la primera variante bajada."""
    if os.path.isdir(os.path.join(O, src)):
        return os.path.join(O, src)
    for d in sorted(os.listdir(O)):
        if d.rsplit("_", 1)[0] in (src, src + "b", src + "c", src + "met"):
            return os.path.join(O, d)
    raise FileNotFoundError(src)


def cuadro_palabra(p, desde):
    for w in PAL:
        if w["w"].strip(".,…").lower().rstrip(".") == p.lower() and round(w["t"] * FPS) >= desde - 2:
            return round(w["t"] * FPS)
    raise KeyError(p)


def libres(nombre):
    """Imágenes bajadas para esa ráfaga que el plan no usa (para los rellenos nuevos de v3)."""
    usadas = set()
    for pl in PLAN.values():
        for e in pl:
            if e[2]:
                try:
                    usadas.add(os.path.basename(resolver(e[2])))
                except FileNotFoundError:
                    pass
    pre = nombre.lower()
    return [d for d in sorted(os.listdir(O)) if d.startswith(pre) and d not in usadas]


def v3(nombre, plan):
    """v3 (juez 5/10 dos veces: 'parece una presentación de fotos'): las claves ocupaban la mitad de cada ráfaga
    (4-5 de ~20 cuadros). Cada clave queda en 11 cuadros y lo que sobra va a rellenos nuevos de 3-4 cuadros."""
    cm = int(AJ["clave_max"])
    pool, out = libres(nombre), []
    for n, tipo, src, op, pal in plan:
        resto = n - cm
        if pal and resto >= 3 and pool:
            out.append((cm, tipo, src, op, pal))
            k = resto // 3
            partes = [3] * k
            partes[-1] += resto - 3 * k
            for c in partes:
                out.append((c, "img", pool.pop(0) if pool else src, dict(modo="lleno"), None))
        else:
            out.append((n, tipo, src, op, pal))
    return out


def v2(plan):
    """v2 (juez 5/10, 'presentación de fotos'): el círculo queda solo para las claves; los rellenos van a cuadro lleno.
    Entre rellenos, parpadeo de 1 cuadro crema/negro alternado (2 de cada 3), robado al relleno anterior: la suma no cambia."""
    out, k, alt = [], 0, 0
    for i, (n, tipo, src, op, pal) in enumerate(plan):
        if tipo == "img" and not pal and op.get("modo", "circulo") == "circulo":
            op = dict(op, modo="lleno")
        nxt = plan[i + 1] if i + 1 < len(plan) else None
        if tipo in ("img", "esp", "cat") and not pal and n >= 4 and nxt and nxt[1] in ("img", "esp", "cat"):
            k += 1
            if k % 3:
                out.append((n - 1, tipo, src, op, pal))
                out.append((1, "crema" if alt % 2 == 0 else "negro", None, {}, None))
                alt += 1
                continue
        out.append((n, tipo, src, op, pal))
    return out


def verificar(nombre, plan):
    a, b = (round(t * FPS) for t in RAF[nombre])
    f, errores, claves = a, [], []
    for n, tipo, src, op, pal in plan:
        if pal:
            cw = cuadro_palabra(pal, f)
            if not (0 <= f - cw <= 1):
                errores.append("%s: arranca en %d, la palabra en %d" % (pal, f, cw))
            if not 9 <= n <= 33:
                errores.append("%s dura %d" % (pal, n))
            claves.append((pal, f, n))
        elif tipo in ("img", "cat", "esp") and not 3 <= n <= 5:
            errores.append("relleno %s dura %d" % (src, n))
        f += n
    suma = sum(e[0] for e in plan)
    if suma != b - a:
        errores.append("suma %d, deberia ser %d" % (suma, b - a))
    return a, b, suma, claves, errores


def norm(w):
    return w.strip(".,;:!?¿¡…\"").lower()


def partes(g):
    """parte g cuadros en rellenos de 3 a 5 (None si g es 1 o 2)"""
    if g == 0:
        return []
    if g < 3:
        return None
    n = -(-g // 5)
    return [g // n + (1 if j < g % n else 0) for j in range(n)]


def borrador(nombre):
    """Plan de una ráfaga sin imágenes elegidas: destello blanco, cada clave del plan que cae adentro (en su cuadro, en
    círculo, hasta la próxima clave o 20 cuadros) y rellenos de 3-5 cuadros a lleno con las imágenes bajadas de esa
    ráfaga (prefijo r1, r2...). Es un punto de partida: mirar la hoja de control y corregir en plan.json."""
    a, b = (round(t * FPS) for t in RAF[nombre])
    pool = libres(nombre)
    if not pool:
        sys.exit(f"{nombre}: no hay imágenes bajadas que empiecen con '{nombre.lower()}' en {O} (correr bajar.py)")
    k = [0]

    def toma():
        src = pool[k[0] % len(pool)]
        k[0] += 1
        return src
    cl = []
    for w, t in PLN["claves"]:
        for p in PAL:
            if norm(p["w"]) == norm(w) and abs(p["t"] - t) <= 0.35:
                f = round(p["t"] * FPS)
                if a + 1 <= f <= b - 12 and (not cl or f - cl[-1][1] >= 9):
                    cl.append((w, f))
                break
    out, f = [(1, "blanco", None, {}, None)], a + 1
    if cl and cl[0][1] == a:                       # la primera clave cae justo en la entrada: el blanco la corre 1 cuadro
        cl[0] = (cl[0][0], a + 1)
    for j, (w, cw) in enumerate(cl):
        g = cw - f
        ps = partes(g)
        if ps is None:                             # 1-2 cuadros sueltos: al ítem anterior
            n0, *resto_ = out[-1]
            out[-1] = (n0 + g, *resto_)
            ps = []
        for c in ps:
            out.append((c, "img", toma(), {"modo": "lleno"}, None))
        f = cw
        sig = cl[j + 1][1] if j + 1 < len(cl) else b
        n = max(9, min(20, sig - f - (3 if sig - f >= 12 else 0), b - f))
        out.append((n, "img", toma(), {"modo": "circulo"}, w))
        f += n
    ps = partes(b - f)
    if ps is None:
        n0, *resto_ = out[-1]
        out[-1] = (n0 + b - f, *resto_)
        ps = []
    for c in ps:
        out.append((c, "img", toma(), {"modo": "lleno"}, None))
    json.dump([list(e) for e in out], open(os.path.join(B, "borrador_%s.json" % nombre), "w"), ensure_ascii=False, indent=0)
    print("  %s: BORRADOR automático (%d claves) -> broll/borrador_%s.json" % (nombre, len(cl), nombre))
    return out


def main():
    for nombre, r in PLN["rafagas"].items():
        PLAN[nombre] = [tuple(e) for e in r["imagenes"]]
    for nombre in PLAN:
        if not PLAN[nombre]:
            PLAN[nombre] = borrador(nombre)
    sel = [s for s in sys.argv[1:] if s in PLAN] or list(PLAN)
    js_path = os.path.join(B, "rafagas.json")
    js = json.load(open(js_path)) if os.path.exists(js_path) else {}
    ok = True
    for nombre in sel:
        plan = PLAN[nombre]
        if AJ["clave_max"]:
            plan = v3(nombre, plan)
        if AJ["parpadeos"]:
            plan = v2(plan)
        a, b, suma, claves, err = verificar(nombre, plan)
        print(nombre, "cuadros %d-%d = %d | suma %d | claves %s" % (a, b, b - a, suma, claves))
        for e in err:
            print("   ERROR", e)
        ok &= not err
        carpeta = os.path.join(B, nombre)
        os.makedirs(carpeta, exist_ok=True)
        for v in os.listdir(carpeta):
            os.remove(os.path.join(carpeta, v))
        lista, prev = [], None
        for i, (n, tipo, src, op, pal) in enumerate(plan, 1):
            if tipo == "img":
                c = T.tratar(resolver(src), **op)
            elif tipo == "esp":
                c = T.espiral(T.tratar(resolver(src), **op))
            elif tipo == "cat":
                c = T.catalogo(resolver(src), **op)
            elif tipo in ("crema", "negro"):
                c = T.plano(tipo)
            elif tipo == "blanco":
                c = T.blanco()
            elif tipo == "estela":
                c = T.estela()
            elif tipo == "neg":
                c = T.negativo(prev)
            elif tipo == "ten":
                c = T.tenido(prev, op["color"])
            if tipo in ("img", "esp", "cat"):
                prev = c
            arch = "%s/%03d.png" % (nombre, i)
            T.guardar(c, os.path.join(B, arch))
            e = {"archivo": arch, "cuadros": n, "clave": bool(pal), "palabra": pal}
            if tipo in ("blanco", "estela", "crema", "negro"):
                e["tipo"] = "flash"
            elif tipo in ("neg", "ten"):
                e["tipo"] = "negativo"
            elif tipo == "esp":
                e["tipo"] = "espiral"
            if src:
                e["fuente"] = os.path.basename(resolver(src))
            lista.append(e)
        js[nombre] = lista
        json.dump(js, open(js_path, "w"), ensure_ascii=False, indent=1)
    print("TODO OK" if ok else "HAY ERRORES")


if __name__ == "__main__":
    main()
