import numpy as np, wave
SR = 44100; DUR = 45.0
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(7)
def nf(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[: j - i] * g
def tt(d): return np.arange(int(d * SR)) / SR
def pluck(m, d=0.35, dec=9):
    t = tt(d); f = nf(m)
    return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)) * np.exp(-dec*t)
def tone(m, d, a=0.02):
    t = tt(d); f = nf(m)
    env = np.minimum(1, t / a) * np.minimum(1, (d - t) / 0.08)
    return (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t) + 0.12*np.sin(6*np.pi*f*t)) * env
def noise(d, dec):
    t = tt(d); return rng.standard_normal(len(t)) * np.exp(-dec * t)

# --- A: sneaky pizzicato, 0-20s, 112 bpm, E minor
b = 60 / 112
mel = [64, None, 67, None, 69, None, 70, 71, 64, None, 67, None, 70, 69, 67, None]
bass = [40, 47, 40, 47, 43, 50, 42, 47]
k = 0; t0 = 0.0
while t0 < 19.8:
    m = mel[k % 16]
    if m: add(pluck(m + (12 if (k // 16) % 2 else 0)), t0, 0.22)
    if k % 2 == 0: add(pluck(bass[(k // 2) % 8], 0.5, 6), t0, 0.3)
    k += 1; t0 += b / 2
# --- B: march, 20-38s, 120 bpm, C major
b = 0.5
melB = [72, 72, 74, 76, 76, 74, 72, 67, 69, 71, 72, 74, 76, 79, 76, 72]
chords = [[48, 55], [53, 60], [55, 62], [48, 55]]
t0 = 20.0; k = 0
while t0 < 37.8:
    add(tone(melB[k % 16], b * 0.85), t0, 0.12)
    c = chords[(k // 4) % 4]
    for m in c: add(tone(m, b * 0.4), t0, 0.12)
    add(np.sin(2*np.pi*55*tt(0.25)) * np.exp(-18*tt(0.25)), t0, 0.5)  # kick
    if k % 2: add(noise(0.18, 25), t0, 0.12)  # snare
    k += 1; t0 += b
# --- C: lullaby, 38-45s
lul = [76, 79, 72, 74, 76, 72, 71, 72]
for i, m in enumerate(lul):
    add(tone(m, 0.85, 0.15), 38.2 + i * 0.85, 0.12)
    add(tone(m - 24, 0.85, 0.2), 38.2 + i * 0.85, 0.08)

# --- SFX
def meow(d=0.9, f0=650):
    t = tt(d); u = t / d
    f = f0 * (0.8 + 0.6 * np.sin(np.pi * u) ** 0.7) * (1 - 0.25 * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h) / h for h in range(1, 6))
    return s * np.sin(np.pi * u) ** 0.6 * 0.6
add(meow(1.1), 2.4, 0.45)
add(meow(0.7, 720), 9.0, 0.4)
add(meow(0.5, 800), 21.2, 0.45)
for s in range(5):  # clock tick
    add(noise(0.03, 200), s + 0.1, 0.35)
# cup scraping 13.2-17.2
t = tt(4.0); scr = rng.standard_normal(len(t))
scr = np.convolve(scr, np.ones(6) / 6, "same") * (0.5 + 0.5 * np.sin(2*np.pi*7*t)) * np.minimum(1, t / 0.2)
add(scr, 13.2, 0.12)
add(np.sin(2*np.pi*900*tt(0.15)) * np.exp(-20*tt(0.15)), 17.4, 0.3)  # "!" ping
# kibble pour 28.3-31.2
for i in range(90): add(noise(0.02, 300), 28.3 + rng.uniform(0, 2.9), 0.25)
# crunching 31.3-37.5
for i in range(60): add(noise(0.05, 80), 31.3 + i * 0.1 + rng.uniform(0, 0.03), 0.3 * (i % 2 + 0.5))
# purr 38.5-44.5
t = tt(6.0); purr = np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40, "same")
purr *= (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (6 - t) / 0.8)
add(purr, 38.5, 1.2)
# sigh 41.6
t = tt(1.4); sigh = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, "same") * np.sin(np.pi * t / 1.4) ** 2
add(sigh, 41.6, 0.5)

# master fade + normalize
T = np.arange(N) / SR
out *= np.minimum(1, T / 0.3) * np.clip((DUR - T) / 1.5, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
pcm = (out * 32767).astype(np.int16)
with wave.open("/tmp/audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
