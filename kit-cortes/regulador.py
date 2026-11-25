#!/usr/bin/env python3
"""Regulador de potencia de la Mac (11/10/26): que nunca pase del 90 % (17/11/26; antes 80, 70, 90, 80 y 90), sin perder trabajo.

Por qué existe: Leandro quiere la Mac como mucho al 80 % sumando todos los chats (23/10/26: bajó de 90 a 80; el
22/10/26 lo había subido de 80 a 90 con varios videos a la vez). El turnero (turno.sh) limita
cuántos trabajos pesados arrancan, pero cada render de Remotion usa la mitad de la Mac por su cuenta y hay trabajos
que no pasan por el turnero. Este regulador mira el uso real cada ~2 s y frena lo pesado sin cortarlo.

Versión 2 (19/10/26): la primera frenaba de a un trabajo cada ~8 s y nunca tocaba Remotion ni Whisper, así que la
Mac seguía llegando al 90-100 % (los ffmpeg cortos terminaban antes de que los agarrara). Ahora:
  1. Pasado del 55 %: TODO lo pesado pasa a segundo plano a la vez, también los hijos nuevos (taskpolicy -b: corre
     solo en los 12 núcleos de eficiencia; los 6 de rendimiento quedan para la Mac). Se ve como prioridad 4 en ps.
  2. Pasado del 74 %: freno a ratos (como cpulimit). Cada medio segundo congela lo pesado una fracción del tiempo
     y lo suelta; la fracción sube mientras el uso pase del 74 % (de golpe si se dispara) y baja cuando cae
     debajo del 68 % (así oscila por debajo del 80). Las paradas
     duran menos de medio segundo, así que no vence ningún tiempo límite: también vale para Remotion y Whisper,
     pero a ellos como mucho se los frena la mitad del tiempo (el resto, ffmpeg, Demucs, Python, hasta 85 %).
     v3: si ya hay algo en segundo plano, lo pesado que arranca va directo ahí (antes saltaba al 95 % 1-2 s).
  3. (v3, 22/10/26) Lo que pasó a segundo plano se queda ahí hasta terminar. Antes volvía a primer plano tras 2 min
     tranquilos y un solo render de vuelta en todos los núcleos llevaba la Mac del 38 al 99 %.
Al salir (o al arrancar, si quedó algo de una corrida anterior) suelta todo: nunca deja un proceso congelado.

Versión 5 (17/11/26): Leandro: "que uses el 90 % pero mientras va sacando videos, no que se quede en una cola sin
avanzar". En v4 el freno congelaba a TODOS por igual: con 25 trabajos cada uno avanzaba al 3 % y no terminaba ninguno.
Ahora va por orden de llegada: los K más viejos corren a toda máquina (en todos los núcleos) y el resto espera
congelado (Remotion y Whisper, como mucho la mitad del tiempo). K baja si la Mac pasa del 87 % y sube si baja del 82 %.
Así los videos van saliendo de a uno y la Mac queda cerca del 85-90 %. Ya no se manda nada a los núcleos de eficiencia.

uso:  python3 regulador.py            # corre el regulador (uno solo por Mac; si ya hay uno, sale)
      python3 regulador.py arrancar   # lo deja corriendo en segundo plano, aunque se cierre el chat
      python3 regulador.py estado     # uso actual y qué tiene frenado
      python3 regulador.py esperar    # espera su turno (en fila, de a uno) a que haya lugar antes de algo pesado:
                                      # uso < 75 %, < 4 renders y RAM usada < 85 % (v4)
      python3 regulador.py parar      # lo detiene y suelta todo
"""
import json, os, re, signal, subprocess, sys, threading, time
from pathlib import Path

DIR = Path.home() / ".local/share/regulador"
PIDF, ESTF, LOG = DIR / "pid", DIR / "estado.json", DIR / "log.txt"
FONDO, TOPE, BAJAR, LIBRE = 200.0, 87.0, 82.0, 70.0  # % de toda la Mac (v5: FONDO apagado; el orden de llegada manda)
FONDO_MIN = 30                             # s debajo de LIBRE antes de volver a primer plano
DE_A_UNO = 20                              # s entre un trabajo y el siguiente al volver a primer plano
CADA = 1                                   # s entre mediciones (top tarda ~1 s más)
PERIODO = 0.5                              # s de cada vuelta del freno a ratos
MAX_PROTEGIDO, MAX_RESTO = 0.5, 0.85       # fracción máxima congelada: Remotion/Whisper y el resto

PESADO = re.compile(r"recorte_lote|mascaras\.py|chrome-headless-shell|(^|/)ffmpeg( |$)|mlx_whisper|demucs|remotion (render|still)")
NO_PAUSAR = re.compile(r"chrome-headless-shell|remotion|mlx_whisper|whisper")
SHELL = re.compile(r"^(\S*/)?(zsh|bash|sh)( |$)")   # su comando puede nombrar ffmpeg o remotion sin serlo
RAIZ_FIN = re.compile(r"(^|/)(zsh|bash|sh|launchd|claude|disclaimer)( |$)|Claude\.app|claude-code/")


def log(m):
    DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(time.strftime("%m-%d %H:%M:%S ") + m + "\n")


def uso():
    """% de CPU de toda la Mac (segunda muestra de top, la primera viene sin promedio)."""
    out = subprocess.run(["top", "-l", "2", "-n", "0", "-s", "1"], capture_output=True, text=True).stdout
    idle = re.findall(r"CPU usage:.*?([\d.]+)% idle", out)
    return 100.0 - float(idle[-1]) if idle else 0.0


def procesos():
    out = subprocess.run(["ps", "-Ao", "pid=,ppid=,stat=,command="], capture_output=True, text=True).stdout
    t = {}
    for l in out.splitlines():
        p = l.split(None, 3)
        if len(p) == 4:
            t[int(p[0])] = (int(p[1]), p[2], p[3])
    return t


def trabajos(t):
    """{raíz: [pids]}: cada proceso pesado se agrupa bajo su antepasado más alto que no sea la terminal ni Claude."""
    hijos = {}
    for pid, (pp, _, _) in t.items():
        hijos.setdefault(pp, []).append(pid)
    raices = set()
    for pid, (pp, _, c) in t.items():
        if SHELL.search(c) or not PESADO.search(c):
            continue
        r = pid
        while t.get(r, (1,))[0] in t and t[r][0] > 1 and not RAIZ_FIN.search(t[t[r][0]][2]):
            r = t[r][0]
        raices.add(r)
    grupos = {}
    for r in raices:
        if any(o != r and r in desc(o, hijos) for o in raices):
            continue                      # ya está adentro de otro trabajo
        grupos[r] = desc(r, hijos)
    return grupos


def desc(r, hijos):
    vis, pila = [], [r]
    while pila:
        x = pila.pop()
        vis.append(x)
        pila.extend(hijos.get(x, []))
    return vis


def señal(pids, s):
    for p in pids:
        try:
            os.kill(p, s)
        except (ProcessLookupError, PermissionError):
            pass


def segundo_plano(pids, si):
    for p in pids:
        subprocess.run(["taskpolicy", "-b" if si else "-B", "-p", str(p)], capture_output=True)


def guardar(e):
    DIR.mkdir(parents=True, exist_ok=True)
    ESTF.write_text(json.dumps(e))


def leer():
    try:
        return json.loads(ESTF.read_text())
    except Exception:
        return {"fondo": {}, "pausa": {}}


def soltar_todo(e):
    señal([p for pids in e.get("freno", {}).values() for p in pids], signal.SIGCONT)
    fondo = e.get("fondo", [])
    segundo_plano(fondo, False)
    if fondo or e.get("freno"):
        log(f"suelto todo: {len(fondo)} proceso(s) en segundo plano, {len(e.get('freno', {}))} trabajo(s) frenados")
    guardar({"fondo": [], "freno": {}, "frac": 0})


def nombre(r, t):
    c = t.get(int(r), (0, "", "?"))[2]
    return re.sub(r"\s+", " ", c)[:110]


class Freno(threading.Thread):
    """Congela y suelta los trabajos pesados a ratos. objetivos: {raíz: (pids, fracción)}."""
    def __init__(self):
        super().__init__(daemon=True)
        self.lock, self.objetivos, self.vivo = threading.Lock(), {}, True

    def run(self):
        parados = set()
        while self.vivo:
            with self.lock:
                obj = [(f, pids) for pids, f in self.objetivos.values() if f > 0]
            quietos = {p for f, pids in obj if f >= 1 for p in pids}      # v5: esperan su turno congelados
            señal(list(parados - quietos), signal.SIGCONT)                 # les tocó: siguen
            señal(list(quietos), signal.SIGSTOP); parados = quietos        # (también sus hijos nuevos)
            obj = [(f, pids) for f, pids in obj if f < 1]
            if not obj:
                time.sleep(PERIODO); continue
            obj.sort(key=lambda x: x[0])
            for _, pids in obj:
                señal(pids, signal.SIGSTOP)
            t0 = time.time()
            try:
                for f, pids in obj:
                    time.sleep(max(0.0, t0 + f * PERIODO - time.time()))
                    señal(pids, signal.SIGCONT)
            finally:
                for _, pids in obj:                  # pase lo que pase, nadie queda congelado
                    señal(pids, signal.SIGCONT)
            time.sleep(max(0.0, t0 + PERIODO - time.time()))
        señal(list(parados), signal.SIGCONT)

    def parar(self):
        self.vivo = False
        self.join(timeout=3)                         # que no vuelva a congelar después de soltar
        with self.lock:
            señal([p for pids, _ in self.objetivos.values() for p in pids], signal.SIGCONT)
            self.objetivos = {}


def correr():
    DIR.mkdir(parents=True, exist_ok=True)
    if PIDF.exists():
        try:
            os.kill(int(PIDF.read_text()), 0)
            print("ya hay un regulador corriendo"); return
        except (ProcessLookupError, ValueError):
            pass
    PIDF.write_text(str(os.getpid()))
    soltar_todo(leer())                        # restos de una corrida anterior
    fr = Freno(); fr.start()
    fondo, frac, bajo_desde, alto, aviso, suelta = set(), 0.0, None, 0, 0, 0.0
    conocidos = set()                                    # pesados ya vistos (para notar los que arrancan)
    llegada, k, cambio_k = {}, 99, 0.0                   # v5: cuándo llegó cada trabajo y cuántos van a full

    def salir(*_):
        fr.parar()
        soltar_todo({"fondo": list(fondo), "freno": {"x": []}})
        PIDF.unlink(missing_ok=True); log("regulador detenido"); sys.exit(0)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, salir)
    log(f"regulador v5 arranca (por orden de llegada; freno desde {TOPE:.0f} %)")
    while True:
        u = uso()
        t = procesos()
        g = trabajos(t)
        todos = {p for pids in g.values() for p in pids if p in t}
        fondo &= set(t)                                  # olvidar los que terminaron
        ahora = time.time()
        # 1. segundo plano: todo lo pesado a la vez, también lo nuevo
        # con la Mac ocupada (algo ya en segundo plano), lo que arranca va directo ahí: si no, salta al 95 % 1-2 s
        # v4: lo nuevo ya no va directo a segundo plano (con FONDO en 85 dejaba la Mac en ~50 %); el freno ataja picos
        if u > FONDO:
            nuevos = todos - fondo
            if nuevos:
                segundo_plano(nuevos, True); fondo |= nuevos
                if ahora - aviso > 30:                   # el log, como mucho cada 30 s
                    log(f"{u:.0f} %: a segundo plano {len(nuevos)} proceso(s)"); aviso = ahora
        conocidos = (conocidos | todos) & set(t)
        # 3. (v4, 17/11/26) con lugar de sobra (< LIBRE durante FONDO_MIN s), lo de segundo plano vuelve a todos los
        #    núcleos de a un trabajo cada DE_A_UNO s. En v3 quedaban en los de eficiencia hasta terminar y la Mac
        #    se quedaba en ~40 % con 17 trabajos en fila. Si uno de vuelta la dispara, el freno de 87 % la ataja.
        if fondo and u < LIBRE:
            bajo_desde = bajo_desde or ahora
            if ahora - bajo_desde > FONDO_MIN and ahora - suelta > DE_A_UNO:
                for r, pids in g.items():
                    vs = [p for p in pids if p in fondo]
                    if vs:
                        segundo_plano(vs, False); fondo -= set(vs); suelta = ahora
                        log(f"{u:.0f} %: vuelve a primer plano 1 trabajo ({len(vs)} proceso(s))"); break
        else:
            bajo_desde = None
        # 2. (v5) por orden de llegada: los k más viejos a toda máquina, el resto congelado hasta su turno
        for r in g:
            llegada.setdefault(r, ahora)
        llegada = {r: v for r, v in llegada.items() if r in g}
        orden = sorted(g, key=lambda r: (llegada[r], r))
        k = min(k, max(1, len(orden)))
        if u > TOPE and ahora - cambio_k > 2:
            k = max(1, k - (2 if u > 97 else 1)); cambio_k = ahora   # de a uno: si no, oscila 1-4
        elif u < BAJAR and ahora - cambio_k > 4 and k < len(orden):
            k += 1; cambio_k = ahora
        antes = frac
        if u > TOPE:
            alto += 1
            frac = min(MAX_RESTO, frac + 0.05 + (u - TOPE) / 60)   # a 97 % sube 0,43 de una
        else:
            alto = 0
            if u < BAJAR:
                frac = max(0.0, frac - 0.05)
        objetivos = {}
        for i, r in enumerate(orden):
            pids = g[r]
            vivos = [p for p in pids if p in t]
            protegido = any(NO_PAUSAR.search(t[p][2]) and not SHELL.search(t[p][2]) for p in vivos)
            if i < k:
                objetivos[r] = (vivos, 0.0 if k > 1 else min(frac, MAX_PROTEGIDO if protegido else MAX_RESTO))
            else:
                objetivos[r] = (vivos, MAX_PROTEGIDO if protegido else 1.0)
        with fr.lock:
            fr.objetivos = objetivos
        if (antes == 0) != (frac == 0) or abs(frac - antes) >= 0.2:
            log(f"{u:.0f} %: freno {frac*100:.0f} % del tiempo ({len(g)} trabajo(s))" if frac else f"{u:.0f} %: freno suelto")
        if k != getattr(correr, "k_log", None):
            correr.k_log = k; log(f"{u:.0f} %: a toda máquina {min(k, len(orden))} de {len(orden)} trabajo(s)")
        guardar({"fondo": sorted(fondo), "freno": {str(r): v[0] for r, v in objetivos.items() if v[1] > 0},
                 "frac": round(frac, 2), "uso": round(u), "k": k, "n": len(orden)})
        time.sleep(CADA)


def ram():
    """% de RAM usada (como la mide macOS: 100 - memoria libre)."""
    out = subprocess.run(["memory_pressure", "-Q"], capture_output=True, text=True).stdout
    m = re.search(r"free percentage: (\d+)", out)
    return 100.0 - float(m.group(1)) if m else 0.0


def renders(t):
    return sum(1 for _, (_, _, c) in t.items() if re.search(r"node .*remotion (render|still)", c))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "correr"
    if cmd == "correr":
        correr()
    elif cmd == "arrancar":
        subprocess.Popen([sys.executable, __file__], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(1); print("regulador en marcha")
    elif cmd == "parar":
        try:
            os.kill(int(PIDF.read_text()), signal.SIGTERM); print("regulador detenido")
        except Exception:
            soltar_todo(leer()); print("no estaba corriendo; solté lo que hubiera quedado")
    elif cmd == "estado":
        t, e = procesos(), leer()
        vivo = PIDF.exists() and subprocess.run(["kill", "-0", PIDF.read_text()], capture_output=True).returncode == 0
        print(f"regulador: {'corriendo' if vivo else 'apagado'} · uso {uso():.0f} % · renders {renders(t)}")
        if e.get("fondo"):
            print(f"  segundo plano: {len([p for p in e['fondo'] if p in t])} proceso(s)")
        if e.get("n"):
            print(f"  a toda máquina: {min(e.get('k', 0), e['n'])} de {e['n']} trabajo(s); el resto espera su turno congelado")
        if e.get("frac"):
            print(f"  freno a ratos: {e['frac']*100:.0f} % del tiempo sobre {len(e.get('freno', {}))} trabajo(s)")
        for r in e.get("freno", {}):
            print("   ·", nombre(r, t))
    elif cmd == "esperar":
        # Fila (20/10/26): antes todos los que esperaban arrancaban juntos apenas se liberaba lugar y la Mac
        # saltaba al 95 %. Ahora sale de a uno, por orden de llegada, y el siguiente espera 20 s a que el
        # anterior tome carga antes de volver a medir.
        cola = DIR / "cola"; cola.mkdir(parents=True, exist_ok=True)
        yo = cola / f"{time.time():.3f}-{os.getpid()}"
        yo.touch()
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, lambda *_: (yo.unlink(missing_ok=True), sys.exit(1)))
        ult = DIR / "ultima_salida"
        avisado = False
        try:
            while True:
                fila = []
                for f in sorted(cola.iterdir()):
                    try:
                        os.kill(int(f.name.split("-")[-1]), 0); fila.append(f)
                    except (ProcessLookupError, ValueError):
                        f.unlink(missing_ok=True)       # quedó de uno que ya no espera
                    except PermissionError:
                        fila.append(f)
                primero = fila and fila[0] == yo
                pausa = time.time() - (float(ult.read_text()) if ult.exists() else 0) > 5   # v5: 5 s (antes 20)
                if primero and pausa:
                    u, n, r = uso(), renders(procesos()), ram()
                    if n < 4 and r < 85:                 # v5: la CPU la ordena el regulador por llegada
                        break
                    if not avisado:
                        print(f"esperando lugar: uso {u:.0f} %, {n} render(s), RAM {r:.0f} %", flush=True); avisado = True
                elif not avisado:
                    print(f"en fila: {fila.index(yo) + 1 if yo in fila else '?'} de {len(fila)}", flush=True); avisado = True
                time.sleep(5)
            ult.write_text(str(time.time()))
        finally:
            yo.unlink(missing_ok=True)
        print("hay lugar")
