#!/usr/bin/env python3
"""Cliente minimo del MCP de Premiere (premiere-pro-mcp) por stdio.

uso: python3 ppro.py <tool> '<json args>'            -> llama una herramienta directa
     python3 ppro.py invoke <nombre> '<json args>'     -> via invoke_tool (herramientas del catalogo)
"""
import json, os, select, subprocess, sys, time


def cliente():
    env = dict(os.environ)
    cfg = json.load(open(os.path.expanduser('~/.claude.json')))['mcpServers']['premiere-pro']
    env.update(cfg.get('env', {}))
    p = subprocess.Popen(['premiere-pro-mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env=env, text=True, bufsize=1)
    return p


def rpc(p, obj, esperar=True, timeout=120):
    p.stdin.write(json.dumps(obj) + "\n"); p.stdin.flush()
    if not esperar:
        return None
    t = time.time()
    while time.time() - t < timeout:
        r, _, _ = select.select([p.stdout], [], [], 0.5)
        if r:
            line = p.stdout.readline()
            if line.strip().startswith('{'):
                o = json.loads(line)
                if o.get('id') == obj.get('id'):
                    return o
    return {"error": "timeout"}


def llamar(nombre, args, timeout=180):
    p = cliente()
    rpc(p, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "claude", "version": "1"}}})
    rpc(p, {"jsonrpc": "2.0", "method": "notifications/initialized"}, esperar=False)
    r = rpc(p, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": nombre, "arguments": args}}, timeout=timeout)
    p.kill()
    return r


if __name__ == "__main__":
    if sys.argv[1] == "invoke":
        r = llamar("invoke_tool", {"name": sys.argv[2], "arguments": json.loads(sys.argv[3] if len(sys.argv) > 3 else "{}")})
    else:
        r = llamar(sys.argv[1], json.loads(sys.argv[2] if len(sys.argv) > 2 else "{}"))
    res = r.get("result", r)
    if isinstance(res, dict) and "content" in res:
        for c in res["content"]:
            print(c.get("text", c))
    else:
        print(json.dumps(res, ensure_ascii=False)[:6000])
