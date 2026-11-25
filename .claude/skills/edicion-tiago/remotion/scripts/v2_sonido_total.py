#!/usr/bin/env python3
"""Junta los efectos de todos los tramos de la v2 en un solo sonido.json global (para v2_mezcla_tramo.py) y dice
cuántos hay, cuántos por minuto y el hueco más largo sin efecto.
Cada fuente aporta solo los efectos de su rango [desde, hasta) en cuadros globales (base 24): así un tramo que se
renderizó con un poco de margen no duplica los efectos del vecino.
uso: python3 scripts/v2_sonido_total.py [salida.json]   (por defecto control/v2_sonido_total.json)
"""
import json
import sys
from pathlib import Path

P = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from v2_mezcla import eventos  # noqa: E402  (.tramo.json de comunes -> cuadros locales)

DUR = 1235  # vuelta 9: el cierre de T5 se corrió 12 cuadros (placa 1194, boom 1203); lo pidió el orquestador
FUENTES = [  # (archivo, desde, hasta)
    ("src/v2/tramos/T1/T1.tramo.json", 0, 204),
    ("src/v2/panel/sonido.json", 204, 357),
    ("src/v2/tecnica5s_v3.tramo.json", 357, 464),
    ("src/v2/tramos/T3/T3.tramo.json", 464, 669),
    ("src/v2/tramos/T4/T4.tramo.json", 669, 924),
    ("src/v2/tramos/T5/T5.tramo.json", 924, DUR),
]


def globales(son):
    if "efectos" in son:
        return [(c + son["f0"], n, db) for c, n, db in eventos(son)]
    return [tuple(e) for e in son["eventos"]]


# ---- Vuelta 8 (critica_final48_v7: 119 efectos, 142/min; Tiago ~12/min, 05b ~23/min) ----
# Regla central: cada efecto tiene un TIPO por su nombre y una PRIORIDAD por tipo.
#   1 golpe  (impacto_*): todos quedan; son los golpes de sección y de gigantes (f39, 137, 189, 370, 512, 614, 702, 802, 1131).
#   1 boom   (impacto_grave y sub_final de la placa, f >= BOOM_DESDE): quedan los dos; es lo más fuerte del video.
#   2 acento (nota_*, ding_*, whoosh_*, pop del gigante): quedan solo los de ACENTOS (títulos, tildes, logo, transiciones).
#   3 chico  (clic, pop, tecleo, brillo): quedan solo los de CHICOS (5-8, las acciones que más se ven).
# El resto no se baja de volumen: se borra de la mezcla. Total buscado: 30-34 en 50 s (Leandro: 27-33 está bien).
# Los niveles van en dB CONTRA LA VOZ ("nivel": "voz" en el json; v2_mezcla_tramo.py los convierte):
# Vuelta 9 (critica_final48_v8): boom +3 (por tipo, sin tocar su cuadro: lo mueve T5), tildes -4, whoosh por nombre
# (aire y barrido -5; rápido -9,5: es agudo y en K suena 2,3 dB más que en RMS; con -8 daba -19,7 K y los whoosh de
# Tiago 02 dan -21,0/-22,2 K), golpe con nota encima -1.
NIVEL = {"boom": -5.0, "sub": -8.0, "golpe": -11.0, "nota": -14.0, "tilde": -18.0, "chico": -22.0}
WHOOSH = {"whoosh_rapido": -23.5, "whoosh_aire": -19.0, "whoosh_barrido": -19.0, "brillo_whoosh": -19.0}
GOLPE_CON_NOTA = -1.0  # golpe que comparte cuadro con una nota (CLIENTES, DELEGAR): el momento no pasa a los otros golpes
BOOM_DESDE = 1186
TIPO_POR_NOMBRE = [("sub_final", "boom"), ("impacto_", "golpe"), ("nota_", "nota"), ("ding_", "nota"),
                   ("whoosh_", "whoosh"), ("brillo_whoosh", "whoosh"), ("impacto_whoosh", "golpe")]
# cuadro: (efecto, motivo[, nivel])  -- notas y whoosh elegidos a mano; cada uno marca algo que cambia la escena.
# nivel: "tilde" o dB contra la voz; sin nivel, la nota va a NIVEL["nota"] y el whoosh a WHOOSH[nombre].
# Vuelta 9: si el tramo no tiene ese efecto en ese cuadro pero sí algún otro, el efecto se SUMA (y el otro acento se va).
# Notas en orden (nunca dos iguales seguidas): do mi sol do5 sol mi sol do sol do5 do mi do sol mi.
ACENTOS = {
    189: ("nota_do", "CLIENTES, gigante (sobre el golpe; abre do-mi-sol-do5 con las tildes)"),
    204: ("whoosh_barrido", "transición T1 -> panel"),
    296: ("nota_mi", "tilde 2 del panel (Tiago 06: notas en las tildes 2, 3 y 4; la 1 sin sonido)", "tilde"),
    323: ("nota_sol", "tilde 3 del panel", "tilde"),
    343: ("nota_do5", "tilde 4 del panel", "tilde"),
    397: ("nota_sol", "+50 NEGOCIOS, la caja grande"),
    430: ("nota_mi", "íconos de servicios (uno solo para los tres)"),
    464: ("whoosh_aire", "transición al mapa (T3)"),
    524: ("nota_sol", "título de T3, línea 1 (sol: con mi repetía la de f430)"),
    614: ("nota_do", "DELEGAR, gigante (sobre el golpe)"),
    671: ("whoosh_rapido", "transición a las tarjetas (T4)"),
    719: ("nota_sol", "caja 200 MIL"),
    753: ("whoosh_aire", "entran las baldosas y 200 MIL"),
    783: ("nota_do5", "+10 NEGOCIOS: la caja gira (la cifra que dice Persona)"),
    845: ("nota_do", "logo AGENCIA"),
    890: ("nota_mi", "100 % DEDICADA, el anillo se llena (nota en vez del ding de 6,9 kHz)", -15.0),
    975: ("nota_do", "'100 %', línea 1 del título", -15.0),
    986: ("nota_sol", "GRATUITA, línea 2: más fuerte que la 1 (Tiago 02 6,43/7,70)", -13.0),
    1021: ("whoosh_rapido", "corte de f1020"),
    1050: ("nota_mi", "TÚ - AGENCIA se conectan (mi: sol queda en GRATUITA)"),
}
CHICOS = {  # cuadro: (efecto, motivo)  -- solo las acciones principales; nunca más de 8
    86: ("tecleo_celular", "se escribe ¿Quieres más clientes? en GUIÓN; vuelta 10: arranca en f86 (antes 89 alineado por el pico)"),
    236: ("clic_check", "clic en enviar"),
    574: ("clic_select", "casillas de IMPLEMENTACIÓN (uno para la tanda)"),
    825: ("clic_select", "TU NEGOCIO encaja"),
    924: ("clic_select", "aparece HAZ CLIC ACÁ ABAJO"),
    959: ("clic_burbuja", "clic en el turno de la agenda"),
    1093: ("clic_check", "tilde en Tus campañas"),
    1159: ("clic_select", "entra la píldora 2 HAZ CLIC ACÁ ABAJO (vuelta 9: tapa el hueco f1131-f1203 del cierre nuevo)"),
}
SACAR = {  # (cuadro, efecto): motivo  -- se sacan aunque alguien los vuelva a poner en una lista
    (1199, "tecleo_celular"): "placa: el rótulo no se tipea (critica_final48_v7, arreglo 4)",
    (1211, "tecleo_celular"): "ídem, con el cierre corrido 12 cuadros (vuelta 9)",
}
HUECO_MAX = 60  # 2,5 s sin ningún efecto como máximo


def tipo(c, n):
    if n in ("impacto_grave", "sub_final") and c >= BOOM_DESDE:
        return "boom" if n == "impacto_grave" else "sub"
    for pref, t in sorted(TIPO_POR_NOMBRE, key=lambda x: -len(x[0])):
        if n.startswith(pref):
            return t
    return "chico"


def nivel_acento(c, n):
    e = ACENTOS[c]
    if tipo(c, n) == "whoosh":
        return WHOOSH[n]
    if len(e) > 2:
        return NIVEL[e[2]] if isinstance(e[2], str) else float(e[2])
    return NIVEL["nota"]


def clase(c, n):
    """Para las tablas: boom, golpe, nota, tilde, whoosh o chico."""
    t = tipo(c, n)
    if t in ("boom", "sub", "golpe"):
        return "boom" if t != "golpe" else "golpe"
    if CHICOS.get(c, ("",))[0] == n:
        return "chico"
    if ACENTOS.get(c, ("",))[0] == n:
        return "whoosh" if t == "whoosh" else ("tilde" if ACENTOS[c][2:3] == ("tilde",) else "nota")
    return t


def elegir(todos):
    """Aplica la regla: golpes y boom siempre; acentos y chicos solo los de sus listas; SACAR al final."""
    out, faltan = [], set(ACENTOS) | set(CHICOS)
    hay = {c for c, _, _ in todos}
    for c, n, db in todos:
        t = tipo(c, n)
        if (c, n) in SACAR:
            continue
        if t in ("golpe", "boom", "sub"):
            out.append((c, n, NIVEL[t]))
        elif ACENTOS.get(c, ("",))[0] == n:
            out.append((c, n, nivel_acento(c, n))); faltan.discard(c)
        elif CHICOS.get(c, ("",))[0] == n:
            out.append((c, n, NIVEL["chico"])); faltan.discard(c)
    sumados = sorted(c for c in faltan if c in ACENTOS and c in hay)
    for c in sumados:
        out.append((c, ACENTOS[c][0], nivel_acento(c, ACENTOS[c][0]))); faltan.discard(c)
    if sumados:
        print("sumados por este script (el tramo tenía otro efecto en ese cuadro): "
              + ", ".join(f"f{c} {ACENTOS[c][0]}" for c in sumados))
    if faltan:
        raise SystemExit(f"en ACENTOS/CHICOS hay cuadros que no están en los tramos: {sorted(faltan)}")
    con_nota = {c for c, n, _ in out if n.startswith("nota_")}
    out = [(c, n, db + GOLPE_CON_NOTA if tipo(c, n) == "golpe" and c in con_nota else db) for c, n, db in out]
    if len(CHICOS) > 8:
        raise SystemExit("más de 8 chicos")
    # chequeos: dos iguales seguidos y huecos
    seq = sorted(out)
    for (c1, n1, _), (c2, n2, _) in zip(seq, seq[1:]):
        if n1 == n2:
            print(f"AVISO: dos {n1} seguidos (f{c1}, f{c2})")
    notas = [(c, n) for c, n, _ in seq if n.startswith("nota_")]
    for (c1, n1), (c2, n2) in zip(notas, notas[1:]):
        if n1 == n2:
            print(f"AVISO: dos notas iguales seguidas: {n1} (f{c1}, f{c2})")
    print("notas: " + " ".join(f"f{c}:{n[5:]}" for c, n in notas))
    cont = {}
    for c, n, _ in seq:
        r = clase(c, n)
        cont[r] = cont.get(r, 0) + 1
    print(f"regla: quedan {len(seq)} de {len(todos)} ({cont}); se borran {len(todos) - len(seq)}")
    return seq


def main():
    salida = Path(sys.argv[1]) if len(sys.argv) > 1 else P / "control" / "v2_sonido_total.json"
    todos = []
    for arch, a, b in FUENTES:
        f = P / arch
        if not f.exists():
            print(f"FALTA {arch} ({a}-{b}): sin efectos en ese rango")
            continue
        ev = [e for e in globales(json.load(open(f))) if a <= e[0] < b]
        print(f"{arch}: {len(ev)} efectos en {a}-{b}")
        todos += ev
    todos.sort()
    todos = elegir(todos)
    json.dump({"f0": 0, "dur": DUR, "nivel": "voz", "musica_desde": 137, "musica_baja": [1198, -4.0], "eventos": [list(e) for e in todos]}, open(salida, "w"), indent=1)
    cuadros = sorted({e[0] for e in todos})
    huecos = [(y - x, x, y) for x, y in zip([0] + cuadros, cuadros + [DUR])]
    h = max(huecos)
    if h[0] > HUECO_MAX:
        print(f"AVISO: hueco de {h[0] / 24:.2f} s")
    print(f"total {len(todos)} efectos ({len(todos) / (DUR / 24) * 60:.0f} por minuto) ({len(cuadros)} momentos), {len(cuadros) / (DUR / 24) * 60:.0f} momentos por minuto; "
          f"hueco más largo {h[0] / 24:.2f} s (f{h[1]}-f{h[2]}) -> {salida}")


if __name__ == "__main__":
    main()
