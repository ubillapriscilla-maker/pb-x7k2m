"""Videos largos con el diseño nuevo (7 dic 2026): conteo antes de cada tempo, aviso de cuánto falta para subir."""
import sys, os, wave, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, drumlib as D, largo2 as L2
from multiprocessing import Pool
TMP = '/home/claude/shorts/tmp_largo2'


def _job(a):
    kind, est, bpm, rel, niv, i, mus, tono, dg, pd, sub, bars, bpms, sig = a
    f = f'{TMP}/{kind}{i}.mp4'
    if kind == 'c': tot, wav = L2.conteo(est, bpm, rel, niv, bars, f, bpms, sub)
    else: tot, wav = L2.seg(est, bpm, rel, niv, bars, f, bpms, sig, musica=mus, tono=tono, drums_gain=dg, pd=pd, sub=sub)
    return (kind, i), f, wav, tot


def _leer(wav):
    w = wave.open(wav); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32767; ch = w.getnchannels(); w.close()
    return x.reshape(-1, 2) if ch == 2 else np.stack([x, x], 1)


def construir(nombre, estilo, bpms, relleno, tema, nivel, seg_seg=120, musica=True, tono=0, drums_gain=0.85, pd=None, sub='Toca junto con el video', bars=8):
    os.makedirs(TMP, exist_ok=True); os.makedirs('/home/claude/shorts/largos', exist_ok=True)
    import musica2
    nueva = musica and pd is None
    args = []
    for i, b in enumerate(bpms):
        sig = bpms[i + 1] if i + 1 < len(bpms) else None
        args.append(('c', estilo, b, relleno, nivel, i, False, tono, drums_gain, pd, sub, bars, bpms, sig))
        args.append(('s', estilo, b, relleno, nivel, i, musica and not nueva, tono, drums_gain, pd, sub, bars, bpms, sig))
    with Pool(3) as p: res = {k: (f, w, t) for k, f, w, t in p.map(_job, args)}
    lista, audio, caps, avisos, t = [], [], [], [], 0.0
    for i, b in enumerate(bpms):
        fc, wc, tc = res[('c', i)]; fs, ws, ts = res[('s', i)]
        lista.append(fc); audio.append(_leer(wc) * 0.9); t += tc
        reps = max(1, round(seg_seg / ts))
        caps.append((t, b, reps * ts))
        lista += [fs] * reps
        if nueva:
            dr = _leer(ws)[:, 0]; drf = np.tile(dr, reps)
            ev, _ = D.build_events(estilo, b, relleno, bars); kicks = [e[0] for e in ev if e[1] == 'kick']
            mu = musica2.componer(b, bars * reps, kicks, bars, tonica=60 + (tono % 12 if tono else 2), semilla=sum(map(ord, nombre)) + 7 * i, clic=(drums_gain == 0))
            n = min(len(drf), len(mu)); mix = mu[:n] + drums_gain * drf[:n, None]
            mix = np.tanh(mix * 1.1); audio.append(mix / max(1e-9, np.abs(mix).max()) * 0.9)
        else:
            audio.append(np.tile(_leer(ws), (reps, 1)))
        if i + 1 < len(bpms): avisos.append((t, t + reps * ts))
        t += reps * ts
    allm = np.concatenate(audio)
    o = wave.open(f'{TMP}/audio.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(44100)
    o.writeframes((np.clip(allm, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
    open(f'{TMP}/lista.txt', 'w').write(''.join(f"file '{f}'\n" for f in lista))
    # el tiempo que falta para subir de tempo, escrito por ffmpeg dentro de la cápsula
    x = L2.x_tiempo(); y = 930 + 1
    dt = ','.join(
        f"drawtext=fontfile={D.BOLD}:fontsize=34:fontcolor=0xFFD678:x={x:.0f}:y={y}:enable='between(t,{a:.3f},{e:.3f})':"
        f"text='%{{eif\\:floor(({e:.3f}-t)/60)\\:d}}\\:%{{eif\\:mod(floor({e:.3f}-t),60)\\:d\\:2}}'" for a, e in avisos)
    out = f'/home/claude/shorts/largos/{nombre}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/lista.txt', '-i', f'{TMP}/audio.wav',
                    '-vf', dt, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', out], check=True)
    return out, caps, t
