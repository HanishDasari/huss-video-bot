"""Original background loop for the videos (no samples): soft chords, sub bass and a quiet
half-time trap beat in D major at 143 BPM, to sit under the narration and the huss clip.
Usage: python tools/make_music.py music.mp3"""
import subprocess
import sys

import numpy as np

SR = 44100
BPM = 143
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 16
N = int(round(BARS * BAR * SR))
rng = np.random.default_rng(11)
L = np.zeros(N)
R = np.zeros(N)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):  # small loops only (short events)
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def add(buf, start_s, sig, gain=1.0):
    a = int(start_s * SR) % N
    n = len(sig)
    end = a + n
    if end <= N:
        buf[a:end] += sig * gain
    else:  # wrap around so the loop is seamless
        k = N - a
        buf[a:] += sig[:k] * gain
        buf[: n - k] += sig[k:] * gain


# ---- chords (one per bar): Dmaj7, Bm7, Gmaj7, A6
CHORDS = [[50, 57, 61, 66], [47, 54, 57, 62], [43, 50, 54, 59], [45, 52, 54, 61]]
ROOTS = [38, 35, 31, 33]


def pad_note(f, dur):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.4).clip(0, 1)
    vib = 1 + 0.002 * np.sin(2 * np.pi * 4.5 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    return s * env


def pluck(f, dur=0.5):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * f * t
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) * np.exp(-t / 0.05)) * np.exp(-t / 0.18) * np.minimum(1, t / 0.004)


for bar in range(BARS):
    ch = CHORDS[bar % 4]
    t0 = bar * BAR
    for k, m in enumerate(ch):
        s = pad_note(midi(m), BAR + 0.15)
        pan = 0.35 + 0.1 * k
        add(L, t0, s, 0.06 * (1 - pan) * 2)
        add(R, t0, s, 0.06 * pan * 2)
        # slight detuned double for width
        s2 = pad_note(midi(m) * 1.004, BAR + 0.15)
        add(L, t0, s2, 0.03)
        add(R, t0 + 0.012, s2, 0.03)
    # arpeggio plucks on 8ths, an octave up, every other bar busier
    arp = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12]
    steps = 8 if bar % 2 == 0 else 6
    for i in range(steps):
        f = midi(arp[i % 4])
        p = pluck(f)
        add(L if i % 2 == 0 else R, t0 + i * BEAT / 2, p, 0.035)
    # sub bass: root on beat 1 and the "and" of 2 (half-time trap feel)
    for b in (0.0, 1.5, 2.75):
        dur = 0.9 if b == 0 else 0.45
        t = np.arange(int(dur * SR)) / SR
        f = midi(ROOTS[bar % 4])
        s = np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.exp(-t / 0.6)
        add(L, t0 + b * BEAT, s, 0.16)
        add(R, t0 + b * BEAT, s, 0.16)

# ---- drums
kick_t = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (45 * kick_t + (120 - 45) * 0.03 * (1 - np.exp(-kick_t / 0.03)))) * np.exp(-kick_t / 0.18)
clap_t = np.arange(int(0.25 * SR)) / SR
cn = rng.standard_normal(len(clap_t))
cn = np.convolve(cn, np.ones(6) / 6, mode="same") - np.convolve(cn, np.ones(40) / 40, mode="same")
clap = cn * (np.exp(-clap_t / 0.09) + 0.6 * (clap_t < 0.012) + 0.5 * ((clap_t > 0.018) & (clap_t < 0.026)))
hat_t = np.arange(int(0.05 * SR)) / SR
hn = rng.standard_normal(len(hat_t))
hat = (hn - np.convolve(hn, np.ones(3) / 3, mode="same")) * np.exp(-hat_t / 0.012)

for bar in range(BARS):
    t0 = bar * BAR
    for b in (0.0, 1.5, 2.75):
        add(L, t0 + b * BEAT, kick, 0.33)
        add(R, t0 + b * BEAT, kick, 0.33)
    add(L, t0 + 2 * BEAT, clap, 0.10)
    add(R, t0 + 2 * BEAT, clap, 0.10)
    roll = bar % 4 == 3
    for i in range(8):
        add(L, t0 + i * BEAT / 2, hat, 0.05 if i % 2 == 0 else 0.03)
        add(R, t0 + i * BEAT / 2 + 0.004, hat, 0.04 if i % 2 == 0 else 0.03)
    if roll:  # 16th/32nd hat roll into the next phrase
        for i in range(8):
            add(L, t0 + 3 * BEAT + i * BEAT / 8, hat, 0.025 + 0.004 * i)
            add(R, t0 + 3 * BEAT + i * BEAT / 8, hat, 0.025 + 0.004 * i)

st = np.stack([L, R], axis=1)
st /= np.abs(st).max() / 0.85
pcm = (st * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-af", "lowpass=f=12000", "-c:a", "libmp3lame", "-b:a", "192k", sys.argv[1]], input=pcm, check=True)
print(f"{BARS} bars at {BPM} BPM = {N / SR:.2f} s")
