"""Capítulo 3 · mezcla de audio independiente del video (0 créditos).

    python3 mezcla_cap3.py            # escribe cap3_tiempos.json (subtítulos) y arma la mezcla
    python3 mezcla_cap3.py musica=2   # la otra música

Orden: 1) python3 mezcla_cap3.py tiempos  2) python3 cap3.py  3) python3 mezcla_cap3.py
"""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
A3 = os.path.join(AQUI, "audio_cap3")
A2 = os.path.join(AQUI, "audio_cap2")
SFX = os.path.join(A2, "sfx")
VIDEO = os.path.join(AQUI, "armado", "cap3_video.mp4")
DUR = 35.5

CONFIG = {"musica": "1"}
# Frases dentro de audio_cap3/voz.wav: nombre → (desde, hasta, entra)
FRASES = [
    ("p1", 0.00, 1.65, 0.30),   # Hoy salgo con mi short de lentejuelas…
    ("p2", 2.71, 3.28, 3.40),   # ¿Y mi short?
    ("p3", 3.99, 4.98, 9.95),   # Sí, sí, llévatelo…
    ("p4a", 5.42, 5.61, 14.85),  # Ah.
    ("p4b", 6.73, 7.52, 15.35),  # En ese momento.
    ("p5", 8.37, 9.43, 19.70),  # Y ni siquiera es Año Nuevo.
    ("p6", 9.90, 13.25, 23.00),  # Recuento: una blusa, un short… y contando.
]
CIERRE = (0.0, 2.65, 27.90)   # ¿Quién te pide ropa en el peor momento? Etiquétala y participa.
VOL_VOZ = 1.7
# Música: (desde, hasta, entra, volumen). Golpe y corte en "¿Y mi short?", vuelve con el título.
MUSICA = [(0.0, 3.35, 0.0, 0.36), (14.0, 39.5, 5.0, 0.34)]
EFECTOS = [("whoosh", 4.95, 0.8), ("timbre", 6.55, 1.0), ("whoosh", 7.70, 0.7), ("obturador", 18.05, 0.8),
           ("timbre", 21.2, 1.0), ("chinche", 24.6, 1.0), ("chinche", 25.3, 1.0), ("whoosh", 27.15, 0.8),
           ("notificacion", 32.4, 0.9)]


def tiempos():
    t = {}
    for n, a, b, e in FRASES:
        t[n] = [round(e, 2), round(e + (b - a) + 0.25, 2)]
    t["p4"] = [t["p4a"][0], min(t["p4b"][1], 16.15)]  # no pasa al corte de la terraza
    for k, v in t.items():  # mínimo 1,2 s en pantalla para que se alcance a leer
        if v[1] - v[0] < 1.2:
            v[1] = round(v[0] + 1.2, 2)
    json.dump(t, open(os.path.join(AQUI, "cap3_tiempos.json"), "w"), indent=1)
    return t


def mezclar(cfg):
    ent, fil, voces, mus, resto = [], [], [], [], []

    def entrada(r):
        ent.extend(["-i", r])
        return len(ent) // 2 - 1

    def pista(i, a, b, t, vol, et, fade=0.03):
        fil.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,"
                   f"afade=t=in:d={fade},afade=t=out:st={max(0, b - a - fade)}:d={fade},"
                   f"adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[{et}]")

    v = entrada(os.path.join(A3, "voz.wav"))
    for k, (_, a, b, e) in enumerate(FRASES):
        pista(v, a, b, e, VOL_VOZ, f"v{k}")
        voces.append(f"[v{k}]")
    c = entrada(os.path.join(A3, "voz_cierre.wav"))
    pista(c, *CIERRE, VOL_VOZ, "vc")
    voces.append("[vc]")
    m = entrada(os.path.join(A2, f"musica_{cfg['musica']}.mp3"))
    for k, (a, b, t, vol) in enumerate(MUSICA):
        pista(m, a, b, t, vol, f"m{k}", fade=0.05 if k == 0 else 0.6)
        mus.append(f"[m{k}]")
    for k, (n, t, vol) in enumerate(EFECTOS):
        i = entrada(os.path.join(SFX, f"{n}.mp3"))
        fil.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,"
                   f"adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[e{k}]")
        resto.append(f"[e{k}]")
    fil.append(f"{''.join(voces)}amix=inputs={len(voces)}:normalize=0,asplit=2[voz][llave]")
    fil.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0[mus]")
    fil.append("[mus][llave]sidechaincompress=threshold=0.02:ratio=10:attack=10:release=400[musd]")
    fil.append(f"[voz][musd]{''.join(resto)}amix=inputs={2 + len(resto)}:normalize=0,atrim=0:{DUR}[aout]")
    crudo = os.path.join(A3, "_mezcla_cruda.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(fil),
                    "-map", "[aout]", "-ar", "44100", crudo], check=True)
    r = subprocess.run(["ffmpeg", "-i", crudo, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    integ = float([ln for ln in r.splitlines() if ln.strip().startswith("I:")][-1].split()[1])
    final = os.path.join(AQUI, "armado", f"capitulo3_final_mus{cfg['musica']}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VIDEO, "-i", crudo, "-map", "0:v", "-map", "1:a",
                    "-af", f"volume={-14.0 - integ:.2f}dB,alimiter=limit=0.89", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-t", str(DUR), final], check=True)
    return final


if __name__ == "__main__":
    cfg = dict(CONFIG)
    args = sys.argv[1:]
    if args[:1] == ["tiempos"]:
        print(tiempos())
        sys.exit()
    for a in args:
        k, val = a.split("=")
        cfg[k] = val
    tiempos()
    print(mezclar(cfg))
