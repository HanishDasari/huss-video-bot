# Synthesize a 1.5 s rhythmic "huss, huss, huss" breath: three exhale bursts.
import numpy as np, subprocess, sys
sr = 44100
dur = 1.5
n = int(sr * dur)
rng = np.random.default_rng(7)
out = np.zeros(n)

def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    w = np.exp(-0.5 * ((f - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2)
    return np.fft.irfft(X * w, len(x))

starts = [0.02, 0.50, 0.98]          # three beats, ~0.48 s apart
for i, s in enumerate(starts):
    L = int(sr * 0.40)
    t = np.arange(L) / sr
    noise = rng.standard_normal(L)
    # "h" breath body + a hissy "ss" tail
    h = bandpass(noise, 500, 2200)
    ss = bandpass(rng.standard_normal(L), 4500, 9000)
    att = np.clip(t / 0.025, 0, 1)
    body = att * np.exp(-t / 0.11)
    tail = np.clip((t - 0.06) / 0.04, 0, 1) * np.exp(-np.clip(t - 0.06, 0, None) / 0.10)
    # faint chest "uh" voicing so it sounds like a person, not static
    f0 = 120 - 25 * t / 0.4
    voice = np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.exp(-t / 0.06) * 0.25
    burst = 0.9 * h * body / np.abs(h).max() + 0.55 * ss * tail / np.abs(ss).max() + voice * att
    burst *= [1.0, 0.95, 1.05][i]
    a = int(sr * s)
    out[a:a + L] += burst[: n - a]

# soft chest thump at each onset for rhythm
for s in starts:
    a = int(sr * s); L = int(sr * 0.08); t = np.arange(L) / sr
    out[a:a + L] += 0.35 * np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.025)

out /= np.abs(out).max() / 0.89
pcm = (out * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                "-af", "highpass=f=60,lowpass=f=11000", "-c:a", "libmp3lame", "-b:a", "128k", sys.argv[1]],
               input=pcm, check=True)
