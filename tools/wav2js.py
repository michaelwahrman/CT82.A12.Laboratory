# CT82.A9.Laboratory -- turns the three BBC WAVs in sounds/ into sounds/*.js (so index.html also works opened from disk, where a
# page may not fetch files). Each: cut to its steady part, mixed to mono 16-bit, and for the loops the end crossfaded into the
# start (0.5 s) so it repeats without a click.  Usage: python tools/wav2js.py      (c) 2026 Michael Wahrman. All rights reserved.
import wave, array, base64, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
JOBS = [  # name, file, start s, end s, loop
    ('buzz',  'BBC_07024188_electrical_buzzing.wav',      10.0, 42.0, True),
    ('hum',   'BBC_07043314_futuristic_generator_hum.wav',  6.0, 46.0, True),
    ('laser', 'BBC_07042215_laser_gun.wav',                0.33, 5.45, False),
]
XF = 0.5
for name, fn, t0, t1, loop in JOBS:
    w = wave.open(os.path.join(ROOT, 'sounds', fn)); sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    assert w.getsampwidth() == 2
    a = array.array('h', w.readframes(n))
    m = [sum(a[i * ch + c] for c in range(ch)) / ch for i in range(n)]
    seg = m[int(t0 * sr):int((t1 + (XF if loop else 0)) * sr)]
    if loop:
        x = int(XF * sr); N = len(seg); out = seg[:N - x]
        for i in range(x): out[i] = seg[i] * (i / x) + seg[N - x + i] * (1 - i / x)
    else:
        out = seg; f = int(0.004 * sr)
        for i in range(f): out[len(out) - 1 - i] *= i / f          # no click at the very end
    pcm = array.array('h', (max(-32768, min(32767, int(round(v)))) for v in out))
    js = (f"/* CT82.A9.Laboratory -- {fn} ({t0}-{t1} s, mono{', looped' if loop else ''}), BBC Sound Effects, RemArc licence: "
          f"non-commercial use only; credit bbc.co.uk - (c) copyright BBC. See LICENSES.md. Made by tools/wav2js.py. */\n"
          f"(window.CT82SND = window.CT82SND || {{}}).{name} = {{ sr: {sr}, loop: {'true' if loop else 'false'}, b64: '"
          + base64.b64encode(pcm.tobytes()).decode() + "' };\n")
    open(os.path.join(ROOT, 'sounds', name + '.js'), 'w').write(js)
    print(name, round(len(out) / sr, 2), 's', round(len(js) / 1e6, 1), 'MB')
