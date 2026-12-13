# "huss" v2: three quick spoken-sounding breaths. Each = short voiced "hu" (glottal pulses through an
# /uh/ vowel filter) that slides into a crisp "ss". Faster rhythm than v1 (~0.33 s apart).
import numpy as np, subprocess, sys
sr = 44100
rng = np.random.default_rng(3)
def formant(x, f, bw):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr)
    return np.fft.irfft(X * (1 / (1 + ((fr - f) / bw) ** 2)), len(x))
def one(gain):
    L = int(sr * 0.30); t = np.arange(L) / sr
    # breathy voiced "hu": pulse train at ~115 Hz + aspiration noise, shaped by vowel formants
    f0 = 118 - 20 * t / 0.3
    ph = np.cumsum(f0) / sr
    pulses = (np.mod(ph, 1.0) < 0.08).astype(float)
    src = pulses * 0.8 + rng.standard_normal(L) * 0.35
    vowel = formant(src, 620, 120) + 0.7 * formant(src, 1180, 160) + 0.3 * formant(src, 2500, 300)
    venv = np.clip(t / 0.012, 0, 1) * np.exp(-np.clip(t - 0.03, 0, None) / 0.045) * (t < 0.14)
    ss = formant(rng.standard_normal(L), 6500, 1800)
    senv = np.clip((t - 0.07) / 0.02, 0, 1) * np.exp(-np.clip(t - 0.09, 0, None) / 0.07)
    y = vowel / np.abs(vowel).max() * venv + 0.55 * ss / np.abs(ss).max() * senv
    return gain * y
out = np.zeros(int(sr * 1.15))
for k, (st, g) in enumerate([(0.0, 1.0), (0.33, 0.92), (0.66, 1.05)]):
    y = one(g); a = int(sr * st); out[a:a + len(y)] += y[: len(out) - a]
out /= np.abs(out).max() / 0.89
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                "-af", "highpass=f=80,lowpass=f=11000", "-c:a", "libmp3lame", "-b:a", "128k", sys.argv[1]],
               input=(out * 32767).astype("<i2").tobytes(), check=True)
