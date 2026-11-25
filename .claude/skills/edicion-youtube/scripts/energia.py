#!/usr/bin/env python3
"""Energia (dB RMS, ventanas de 10 ms) del audio, para elegir puntos de corte. Modulo (db) y CLI.
uso: python energia.py <video> t0-t1 [t0-t1 ...]"""
import subprocess, sys
import numpy as np


def db(x, sr=48000):
    """x mono float -> dB por ventana de 10 ms"""
    n = sr // 100; m = len(x) // n
    return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)


if __name__ == "__main__":
    v = sys.argv[1]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-map", "0:a:0", "-ac", "1", "-ar", "48000",
                                      "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    e = db(x)
    for r in sys.argv[2:]:
        a, b = [float(s) for s in r.split("-")]
        print(f"{a:.2f}-{b:.2f}: " + " ".join(f"{int(round(val))}" for val in e[int(a * 100):int(b * 100)]))
