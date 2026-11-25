import numpy as np
def yin(x, sr=48000, hop=0.01, win=0.04, fmin=70, fmax=320, th=0.15):
    """F0 (Hz, nan si no hay voz) cada hop s. x mono float."""
    # bajar a 16 kHz para velocidad
    if sr == 48000:
        from scipy.signal import resample_poly, butter, sosfiltfilt
        x = resample_poly(x, 1, 3); sr = 16000
        x = sosfiltfilt(butter(4, 1000, "low", fs=sr, output="sos"), x)   # solo graves: menos errores de octava
    W, H = int(win * sr), int(hop * sr)
    tmin, tmax = int(sr / fmax), int(sr / fmin)
    n = max(0, (len(x) - W - tmax) // H)
    out = np.full(n, np.nan); conf = np.zeros(n)
    for i in range(n):
        f = x[i * H: i * H + W + tmax]
        a = f[:W]
        if np.sqrt((a ** 2).mean()) < 10 ** (-48 / 20):
            continue
        # diferencia
        cs = np.concatenate([[0], np.cumsum(f ** 2)])
        e2 = cs[W:W + tmax + 1] - cs[:tmax + 1]
        d = (a ** 2).sum() + e2 - 2 * np.correlate(f, a, 'valid')[:tmax + 1]
        c = np.cumsum(d[1:]); d2 = np.ones_like(d); d2[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(c, 1e-12)
        cand = np.where(d2[tmin:] < th)[0]
        if len(cand) == 0:
            continue
        t = cand[0] + tmin
        while t + 1 <= tmax and d2[t + 1] < d2[t]:
            t += 1
        if 1 <= t < tmax:
            a_, b_, c_ = d2[t - 1], d2[t], d2[t + 1]
            den = a_ - 2 * b_ + c_
            tt = t + (0.5 * (a_ - c_) / den if den != 0 else 0)
        else:
            tt = t
        out[i] = sr / tt; conf[i] = 1 - d2[t]
    return out
