"""Capítulo 2 · mezcla de audio independiente del video (0 créditos, segundos de proceso).

El video se renderiza una sola vez (armado/cap2_video.mp4, con cap2.py). Este script
arma la banda sonora (voz + música + efectos) y la une al video. Para cambiar el audio
basta con editar la CONFIGURACIÓN de abajo y volver a correr:

    python3 mezcla_cap2.py            # usa la configuración por defecto
    python3 mezcla_cap2.py voz=A      # otra toma de voz
    python3 mezcla_cap2.py musica=2   # la otra música
    python3 mezcla_cap2.py cierre=0   # sin la frase final

Los audios viven en audio_cap2/ (no se suben al repositorio: voz clonada y licencias).
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(AQUI, "audio_cap2")
SFX = os.path.join(A, "sfx")
VIDEO = os.path.join(AQUI, "armado", "cap2_video.mp4")
DUR = 33.1

# ----------------------------------------------------------------- CONFIGURACIÓN
CONFIG = {"voz": "B", "musica": "1", "cierre": "1"}

# Frases de cada toma: (desde, hasta) dentro del archivo de voz, en segundos.
TOMAS = {
    "B": [(0.25, 1.50), (1.90, 3.62), (4.45, 7.12), (7.72, 10.26), (11.15, 12.42),
          (14.60, 17.24), (17.90, 19.64), (20.30, 22.60), (23.25, 24.30), (24.85, 26.25)],
    "A": [(2.00, 2.95), (3.26, 4.78), (4.97, 7.06), (7.39, 9.22), (9.84, 10.64),
          (11.09, 12.90), (12.90, 14.53), (14.86, 16.92), (17.45, 18.52), (19.93, 21.58)],
}
# Dónde entra cada frase en el video (segundos). Mismo orden que TOMAS.
#  1 Ya van cuatro días · 2 Así que empecé... · 3 Prueba A... · 4 Prueba B... · 5 Y prueba C...
#  6 Esa no es mi Colomba. Es nueva. · 7 La compró con su tarjeta de regalo.
#  8 ¿Saben qué? Esto es buena noticia. · 9 Si ya tiene la suya... · 10 ...al fin me va a devolver la mía.
ENTRADAS = [0.30, 2.70, 6.62, 9.15, 11.75, 13.10, 15.70, 18.00, 20.30, 21.90]
CIERRE = (0.30, 5.20, 26.80)  # "¿Con qué amiga has compartido ropa? Etiquétala..." (desde, hasta, entra)

# Música: (desde, hasta, entra, volumen). Se corta en seco en la prueba C y vuelve con la reacción.
MUSICA = [(0.0, 9.95, 1.80, 0.30), (24.0, 39.5, 17.95, 0.30)]

# Efectos: (archivo, entra, volumen)
EFECTOS = [
    ("chinche", 1.88, 1.0), ("whoosh", 4.20, 0.8), ("whoosh", 5.95, 0.6),
    ("timbre", 6.85, 1.0), ("obturador", 8.95, 0.8), ("timbre", 9.25, 1.0),
    ("obturador", 11.55, 0.8), ("timbre", 11.85, 1.0), ("plumon", 14.80, 0.9),
    ("whoosh", 17.35, 0.6), ("papel", 25.35, 0.9), ("whoosh", 26.10, 0.8),
    ("notificacion", 31.75, 0.9),
]
AMBIENTE = ("cafe", 11.6, 17.4, 0.30)  # ambiente de café bajo la prueba C
VOL_VOZ = 1.7
# ---------------------------------------------------------------------------------


def mezclar(cfg):
    entradas, filtros, voces, resto = [], [], [], []

    def entrada(ruta):
        entradas.extend(["-i", ruta])
        return len(entradas) // 2 - 1

    def pista(i, a, b, t, vol, etiqueta, fade=0.03):
        filtros.append(
            f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,"
            f"afade=t=in:d={fade},afade=t=out:st={max(0, b - a - fade)}:d={fade},"
            f"adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[{etiqueta}]")

    v = entrada(os.path.join(A, f"voz_{cfg['voz']}.mp3"))
    for k, ((a, b), t) in enumerate(zip(TOMAS[cfg["voz"]], ENTRADAS)):
        pista(v, a, b, t, VOL_VOZ, f"v{k}")
        voces.append(f"[v{k}]")
    if cfg["cierre"] == "1":
        c = entrada(os.path.join(A, "voz_cierre.mp3"))
        pista(c, CIERRE[0], CIERRE[1], CIERRE[2], VOL_VOZ, "vc")
        voces.append("[vc]")
    m = entrada(os.path.join(A, f"musica_{cfg['musica']}.mp3"))
    mus = []
    for k, (a, b, t, vol) in enumerate(MUSICA):
        pista(m, a, b, t, vol, f"m{k}", fade=0.4 if k else 0.3)
        mus.append(f"[m{k}]")
    # el corte de la prueba C debe ser seco: sin cola
    for k, (nombre, t, vol) in enumerate(EFECTOS):
        i = entrada(os.path.join(SFX, f"{nombre}.mp3"))
        filtros.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,"
                       f"adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[e{k}]")
        resto.append(f"[e{k}]")
    nombre, t0, t1, vol = AMBIENTE
    i = entrada(os.path.join(SFX, f"{nombre}.mp3"))
    pista(i, 20, 20 + t1 - t0, t0, vol, "amb", fade=0.4)
    resto.append("[amb]")

    filtros.append(f"{''.join(voces)}amix=inputs={len(voces)}:normalize=0,asplit=2[voz][llave]")
    filtros.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0[mus]")
    # la música baja sola cuando habla la voz (ducking)
    filtros.append("[mus][llave]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[musd]")
    filtros.append(f"[voz][musd]{''.join(resto)}amix=inputs={2 + len(resto)}:normalize=0,"
                   f"atrim=0:{DUR},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    os.makedirs(os.path.join(AQUI, "armado"), exist_ok=True)
    final = os.path.join(AQUI, "armado", f"capitulo2_final_voz{cfg['voz']}_mus{cfg['musica']}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VIDEO, *entradas, "-filter_complex",
                    ";".join(filtros), "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "44100", "-t", str(DUR), final], check=True)
    return final


if __name__ == "__main__":
    cfg = dict(CONFIG)
    for arg in sys.argv[1:]:
        k, val = arg.split("=")
        cfg[k] = val
    print(mezclar(cfg))
