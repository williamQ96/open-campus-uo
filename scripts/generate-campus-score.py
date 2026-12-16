# SPDX-License-Identifier: Apache-2.0
"""A Walk Down 13th. Original score CC BY 4.0, Open Campus contributors.
Run with Python, NumPy, SciPy and ffmpeg. No external samples or soundfonts.
"""
from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt

RATE = 24000
BEAT = .6  # 100 BPM, four beats per measure
N = round(40 * 4 * BEAT * RATE)
mix = np.zeros((N, 2))
rng = np.random.default_rng(1313)

# Bass, upper voicing, tune (scale degrees in D, duration in eighths).
# 8 starts the upper octave. A dot leaves space for the answering voice.
score = [
    # Clock over the quiet quad
    (38, [57, 62, 66, 71], "32 51 61 53 21"),
    (37, [57, 61, 64, 69], "33 21 12 .1 51"),
    (35, [54, 59, 62, 69], "62 81 91 83 61"),
    (31, [55, 59, 62, 66], "54 32 21 11"),
    (42, [57, 62, 66, 69], "32 51 81 72 51 31"),
    (35, [57, 59, 62, 66], "63 51 32 .1 31"),
    (40, [55, 59, 62, 66], "42 31 21 52 41 31"),
    (33, [55, 57, 62, 64], "24 .2 11 21"),
    # Walk east, reed answers the mallets
    (38, [57, 62, 66, 76], "32 51 61 52 31 21"),
    (37, [57, 61, 64, 69], "33 21 12 51 71"),
    (35, [54, 59, 62, 69], "82 91 101 93 81"),
    (31, [55, 59, 62, 66], "62 51 31 54"),
    (38, [54, 57, 62, 64], ".1 31 51 81 92 81 51"),
    (42, [54, 57, 61, 64], "73 51 32 21 31"),
    (31, [55, 59, 62, 69], "42 61 81 53 41"),
    (33, [55, 57, 61, 64], "22 31 21 72 .1 51"),
    # Under the firs
    (35, [54, 59, 62, 69], "63 81 102 91 81"),
    (42, [54, 57, 61, 64], "72 51 31 32 .2"),
    (31, [55, 59, 62, 66], ".1 41 61 81 93 81"),
    (38, [54, 57, 62, 66], "54 31 51 61 51"),
    (40, [55, 59, 62, 66], "43 61 82 61 41"),
    (35, [54, 59, 62, 69], "32 51 61 82 91 101"),
    (31, [55, 59, 62, 69], "94 82 61 41"),
    (33, [55, 57, 61, 64], "53 41 22 .1 21"),
    # Band across the lawn
    (31, [55, 59, 62, 66], "42 61 81 102 91 81"),
    (33, [57, 61, 64, 67], "92 71 51 52 .1 51"),
    (42, [57, 62, 66, 69], "32 51 81 103 91"),
    (35, [54, 59, 62, 69], "82 61 51 64"),
    (40, [55, 59, 62, 66], "42 61 81 112 101 91"),
    (42, [54, 57, 61, 64], "103 91 72 51 31"),
    (31, [55, 59, 62, 69], "61 81 91 101 82 61 41"),
    (33, [55, 57, 61, 64], "24 .1 51 61 71"),
    # Back to the clock, suspended dominant and pickup into bar one
    (38, [57, 62, 66, 71], "83 51 32 51 61"),
    (37, [57, 61, 64, 69], "53 21 12 .1 51"),
    (35, [54, 59, 62, 69], "62 81 91 103 91"),
    (31, [55, 59, 62, 66], "82 61 41 54"),
    (42, [57, 62, 66, 69], "32 51 81 72 51 31"),
    (40, [55, 59, 62, 66], "43 31 22 41 61"),
    (33, [55, 57, 62, 64], "53 41 32 21 11"),
    (33, [55, 57, 61, 64], "24 .2 11 21"),
]


def put(beat, samples, pan):
    # Wrap every release and reflection rather than trimming the last beat.
    i = round(beat * BEAT * RATE) % N
    lr = samples[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])
    n = min(N - i, len(lr))
    mix[i:i+n] += lr[:n]
    mix[:len(lr)-n] += lr[n:]


def note(beat, midi, length, voice, amp, pan):
    gate = length * BEAT
    attack, release = {
        'bell': (.004, .92), 'reed': (.027, .135), 'horn': (.048, .2),
        'key': (.006, .25), 'bass': (.009, .08), 'pad': (.19, .42)
    }[voice]
    t = np.arange(round((gate + release) * RATE)) / RATE
    env = np.minimum(1, t / attack) * np.maximum(0, 1 - np.maximum(t - gate, 0) / release) ** 2
    hz = 440 * 2 ** ((midi - 69) / 12)
    p = 2 * np.pi * hz * t
    sin = np.sin
    if voice == 'bell':
        y = (sin(p) + .32 * sin(p * 2.005) + .22 * sin(p * 3.99) * np.exp(-7*t)
             + .08 * sin(p * 5.43) * np.exp(-18*t)) * np.exp(-2.45*t)
    elif voice == 'key':
        y = (sin(p + .84 * sin(2*p)*np.exp(-9*t)) + .26*sin(2*p)) * np.exp(-4*t)
    elif voice == 'bass':
        y = (sin(p) + .27*sin(2*p) + .15*sin(3*p) + .05*sin(5*p)) * (.62 + .38*np.exp(-6*t))
    elif voice == 'pad':
        y = (sin(p*.998) + sin(p*1.002) + .3*sin(2*p) + .16*sin(3*p)) * .55
    else:
        # Small stepped wavetables, slow vibrato and a soft breath transient.
        p += .0028 * hz / 5 * sin(2*np.pi*5*t) * np.minimum(t*3, 1)
        harmonics = [.95, .14, .25, .04, .09, .025, .036] if voice == 'reed' else [1, .4, .22, .16, .07, .05]
        y = sum(a * sin(p * h) for h, a in enumerate(harmonics, 1))
        y = np.round(y * 96) / 96 * (.8 + .2 * np.exp(-8*t))
    put(beat, y * amp * env, pan)


def drum(beat, kind, amp):
    t = np.arange(round(.32*RATE)) / RATE
    if kind == 'kick':
        y = np.sin(2*np.pi*(55*t + 2.1*(1-np.exp(-54*t)))) * np.exp(-16*t)
    else:
        noise = rng.normal(size=len(t))
        if kind == 'brush':
            y = (.45*np.diff(noise, prepend=0) + .38*np.sin(2*np.pi*185*t))*np.exp(-24*t)
        else:
            y = np.diff(noise, n=2, prepend=[0, 0]) * .25 * np.exp(-62*t)
    put(beat, y * np.minimum(1, t*800) * amp, .24 if kind == 'hat' else 0)


def pitch(d):
    return 74 + (d-1)//7*12 + (0, 2, 4, 5, 7, 9, 11)[(d-1)%7]


for bar, (root, chord, tune) in enumerate(score):
    start = 4 * bar
    section = bar // 8
    voice = ('bell', 'reed', 'reed', 'horn', 'bell')[section]
    pos = 0
    for token in tune.split():
        degree, dur = token[:-1], int(token[-1]) / 2
        if degree != '.':
            m = pitch(int(degree))
            if section in (1, 2, 3):
                m -= 12
            b = start + pos
            volume = (.155 if dur > .5 else .129) * (1.12 if voice == 'bell' else .84)
            note(b, m, dur*.88, voice, volume, -.09)
            if section in (1, 3) and dur >= 1:
                note(b+.018, m+12, dur*.9, 'bell', .064, .28)
            if section == 4 and bar < 38:
                note(b+.025, m-12, dur*.83, 'reed', .082, .1)
        pos += dur
    assert pos == 4, bar
    # A lower woodwind answers in the gaps of the first phrase.
    if bar in (1, 3, 5, 7, 9, 11, 17, 19, 21, 23, 27, 31, 33, 35, 37):
        for j, d in enumerate(([5, 3, 2] if bar in (3, 11, 19, 35) else [3, 5, 6] if root == 35 else [5, 7, 9])):
            note(start+2.45+j*.5, pitch(d)-(0 if section in (1, 2) else 12), .43,
                 'bell' if section in (1, 2, 3) else 'reed', .066, .42)
    for j, key in enumerate(chord):
        note(start+j*.013, key, 3.85, 'pad', .03 if section == 0 else .041, (-.6,.48,-.39,.58)[j])
    pattern = ((0, 2, 1, 3), (1, 2, 3, 2), (0, 1, 3, 2), (0, 2, 3, 1))[bar%4]
    for j, i in enumerate(pattern):
        if bar == 39 and j > 1:
            continue
        offbeat = (.0, .75, 1.5, 2.5) if section == 2 else (.0, 1.02, 1.52, 2.52)
        note(start+offbeat[j], chord[i]+12, .63, 'key', .075, -.48)
        if section in (1, 3) or 32 <= bar < 36:
            note(start+j+.515, chord[(i+1)%4], .34, 'key', .062, .47)
    fifth = 45 if root in (37, 42) else root + 7
    note(start, root, 1.38, 'bass', .166, 0)
    if bar != 39:
        note(start+1.52, root+12, .37, 'bass', .089, 0)
        note(start+2, fifth, 1.24, 'bass', .125, 0)
    if 4 <= bar < 38:
        if bar % 2:
            note(start+3.51, score[bar+1][0] + (1 if score[bar+1][0] in (42, 37) else 2), .39, 'bass', .097, 0)
        strength = (.52, .9, .56, 1, .68)[section]
        for j in range(8):
            drum(start+j*.5+.013*(j%2), 'hat', strength*(.04 if j%2 else .022))
        for j in (0, 2.5 if bar%2 else 2):
            drum(start+j, 'kick', strength*.148)
        for j in (1, 3):
            drum(start+j+.016, 'brush', strength*.076)
        if bar in (7, 15, 23, 31):
            for j in range(3):
                drum(start+3.25+j*.25, 'brush', .026+j*.012)

# Stereo room, alternating dotted-eighth reflections, periodic filtering.
dry = mix.copy()
for delay, level in ((.031,.105), (.053,.084), (.088,.061), (.135,.045), (.45,.114), (.9,.051)):
    mix += level * np.roll(dry[:, ::-1], round(delay*RATE), axis=0)
for kind, fc in [('highpass', 36), ('lowpass', 9300)]:
    sos = butter(2, fc, kind, fs=RATE, output='sos')
    mix = sosfilt(sos, np.vstack((mix[-RATE:], mix)), axis=0)[RATE:]
mix = np.tanh(mix*1.35)
# Start near a shared zero crossing just before the downbeat. Center a
# tiny smooth DC correction here to avoid a step when a browser resamples
# the two ends separately. The final beat and its echoes remain intact.
window = np.vstack((mix[-900:], mix[:4]))
cut = min(range(4, 900), key=lambda i: np.max(np.abs(window[i-3:i+4])))
mix = np.roll(mix, 900-cut, axis=0)
mix[np.arange(-120, 121)] -= np.hanning(241)[:, None] * mix[0]
pcm = np.rint(mix * (22400 / np.abs(mix).max())).astype('<i2')
output = Path(__file__).resolve().parents[1] / 'apps/web-preview/public/audio/a-walk-down-13th.flac'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '2',
                '-i', '-', '-compression_level', '8', '-metadata', 'title=A Walk Down 13th',
                '-metadata', 'artist=Open Campus contributors', str(output)], input=pcm.tobytes(), check=True)
