#!/usr/bin/env python3
"""Gera efeitos sonoros e uma música de taverna simples por síntese (sem material de terceiros).
Uso: python3 tools/gerar_sons.py   → assets/audio/*.wav"""
import math, random, struct, wave, os
SR = 22050
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def env(t, a, d, total):
    if t < a: return t / a
    return max(0.0, 1.0 - (t - a) / max(1e-6, d)) if t < total else 0.0

def write(name, samples, vol=0.8):
    peak = max(1e-6, max(abs(x) for x in samples))
    with wave.open(os.path.join(OUT, name + ".wav"), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x / peak * vol)) * 32000)) for x in samples))

def tone(freqs, dur, kind="sine", a=0.005, decay=None, vib=0.0):
    n = int(SR * dur); out = []
    decay = decay or dur
    for i in range(n):
        t = i / SR
        f = freqs[min(len(freqs) - 1, int(t / dur * len(freqs)))] if isinstance(freqs, list) else freqs
        f *= 1 + vib * math.sin(2 * math.pi * 6 * t)
        ph = 2 * math.pi * f * t
        if kind == "sine": v = math.sin(ph)
        elif kind == "tri": v = 2 / math.pi * math.asin(math.sin(ph))
        elif kind == "pluck": v = math.sin(ph) * 0.7 + 0.3 * math.sin(2 * ph) + 0.15 * math.sin(3 * ph)
        else: v = 1.0 if math.sin(ph) > 0 else -1.0
        out.append(v * env(t, a, decay, dur))
    return out

def noise(dur, lp=0.2, a=0.002):
    n = int(SR * dur); out = []; y = 0.0
    for i in range(n):
        y += lp * ((random.random() * 2 - 1) - y)
        out.append(y * env(i / SR, a, dur, dur))
    return out

def mix(*parts):
    n = max(len(p) for p in parts); out = [0.0] * n
    for p in parts:
        for i, x in enumerate(p): out[i] += x
    return out

def concat(*parts):
    o = []
    for p in parts: o += p
    return o

write("card", noise(0.09, 0.5), 0.5)
write("draw", concat(noise(0.05, 0.6), noise(0.05, 0.4)), 0.45)
write("click", tone(900, 0.04, "tri"), 0.4)
write("coin", concat(tone(1318, 0.07, "tri"), tone(1760, 0.18, "tri")), 0.6)
write("loss", tone([660, 554, 440], 0.35, "tri"), 0.55)
write("debt", mix(tone(110, 0.4, "sine"), noise(0.12, 0.1)), 0.7)
write("contest", mix(tone(196, 0.25, "square", decay=0.2), noise(0.15, 0.3)), 0.5)
write("reveal", concat(noise(0.06, 0.7), tone(784, 0.12, "tri")), 0.5)
write("success", concat(tone(523, 0.1, "pluck"), tone(659, 0.1, "pluck"), tone(784, 0.28, "pluck")), 0.6)
write("failure", tone([392, 370, 349, 262], 0.7, "square", vib=0.02), 0.35)
write("victory", concat(*[tone(f, d, "pluck") for f, d in [(523, .12), (659, .12), (784, .12), (1046, .5)]]), 0.6)

# Música: loop curto de taverna em ré dórico (alaúde + bordão), 16 compassos, sem emenda.
bpm = 108; beat = 60 / bpm
mel = [62, 65, 67, 69, 67, 65, 64, 62, 60, 62, 64, 65, 64, 62, 60, 57,
       62, 65, 69, 72, 71, 69, 67, 65, 64, 65, 67, 64, 62, 60, 62, 62]
total = int(SR * beat * len(mel))
music = [0.0] * total
def hz(m): return 440 * 2 ** ((m - 69) / 12)
for i, m in enumerate(mel):
    s = tone(hz(m), beat * 0.95, "pluck", a=0.004, decay=beat * 0.9)
    st = int(i * beat * SR)
    for j, x in enumerate(s):
        if st + j < total: music[st + j] += 0.5 * x
for i in range(0, len(mel), 4):
    root = 50 if (i // 8) % 2 == 0 else 48
    s = tone(hz(root), beat * 4, "tri", a=0.05, decay=beat * 4)
    st = int(i * beat * SR)
    for j, x in enumerate(s):
        if st + j < total: music[st + j] += 0.25 * x
write("music_taverna", music, 0.5)
print("sons gerados em", os.path.abspath(OUT))
