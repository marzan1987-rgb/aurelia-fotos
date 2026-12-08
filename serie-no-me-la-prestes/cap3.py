"""Capítulo 3 · "¿En qué momento?" · montaje final en estilo comercial (0 créditos).

Todas las tomas son clips animados (Seedance 2.0) con transiciones dentro de la cámara:
colgador → tú, lentejuela → recuerdo, recuerdo → presente, flash → terraza, terraza → panel.
Encima van subtítulos, sellos, rótulo de producto, pantalla final y el gancho.

    python3 cap3.py          # arma armado/cap3_video.mp4 (sin audio) y luego la mezcla
El audio se mezcla aparte (mezcla_cap3.py), así se puede cambiar sin volver a renderizar.
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import cap2 as c2  # noqa: E402
from cap2 import CORAL, H, W, FPS, Clip, calido, con_alfa, cortina, post_it, sombra, suave, timbre  # noqa: E402
from cap3_animatic import notificacion, pantalla_final  # noqa: E402

ov = c2.ov
CLIPS = os.path.join(AQUI, "clips")
Y_SUB = c2.Y_SUB
Y_SUB_TERRAZA = 0.81

# Línea de tiempo: (nombre, archivo, entra, dura, desde, grado)
TOMAS = [
    ("colgador", "cap3_prueba_colgador_tu.mp4", 0.0, 5.0, 0.0, None),
    ("lentejuela", "cap3_prueba_lentejuela_sillon.mp4", 6.2, 5.0, 0.0, None),
    ("presente", "cap3_c3_recuerdo_presente.mp4", 11.2, 5.0, 0.0, None),
    ("terraza", "cap3_c4_flash_terraza.mp4", 16.2, 5.0, 0.0, None),
    ("panel", "cap3_c5_terraza_panel.mp4", 22.2, 5.0, 0.0, None),
    ("gancho", "cap3_c6_gancho.mp4", 31.5, 4.0, 0.6, None),
]
T_TIT, T_TIT_FIN = 5.0, 6.2
CONGELA = (21.2, 22.2)  # la terraza se congela: círculo, sello y producto
T_FIN, T_GANCHO = 27.2, 31.5
DUR = 35.5
FLARE = 7.85  # el destello de la lentejuela: un flash blanco funde el paso al recuerdo
FLASH_TERRAZA = 18.15  # el flash de cámara que abre la terraza
T_NOTI = 32.4

TIEMPOS = os.path.join(AQUI, "cap3_tiempos.json")
SUBS = [  # (texto, frase de voz o tiempo fijo, y)
    (["Hoy salgo con mi", "short de lentejuelas…"], "p1", Y_SUB),
    (["…¿Y mi short?"], "p2", Y_SUB),
    (["Cata: «¿Me prestas el", "short para Año Nuevo?»"], (8.2, 9.9), Y_SUB),
    (["Sí, sí, llévatelo…"], "p3", Y_SUB),
    (["…Ah. En ese momento."], "p4", Y_SUB),
    (["Y ni siquiera es Año Nuevo."], "p5", Y_SUB_TERRAZA),
    (["Recuento: una blusa, un short…", "y contando."], "p6", Y_SUB),
]


def construir(tmp):
    clips = {n: Clip(os.path.join(CLIPS, a), g, tmp) for n, a, _, _, _, g in TOMAS}
    tiempos = json.load(open(TIEMPOS)) if os.path.exists(TIEMPOS) else {}
    titulo = ov.tarjeta_titulo("Capítulo 3")
    fin = pantalla_final(["¿Quién te pide ropa", "en el peor momento?"], "Short Lentejuelas Andrea",
                         "Cap. 4 · jueves 10 de diciembre · 20:00", "Ganadora del cap. 2: @por_confirmar")
    noti = notificacion("Mamá", "M", ["Once navideña en mi casa", "Vengan lindas las dos."])
    timbres = {k: timbre(f"PRUEBA {k}") for k in "DE"}
    rotulo = ov.bloque(["Short Lentejuelas Andrea · aureliatienda.cl"], H * 0.17, tam=40, caja=CORAL)
    nombre_short = ov.titulo(["short lentejuelas andrea"], H * 0.17, tam=44)
    flashback = ov.etiqueta_flashback()
    recuento = ov.titulo(["unidad aurelia · recuento"], H * 0.10, tam=40)
    subs = []
    for txt, cuando, y in SUBS:
        a, b = tiempos.get(cuando, (0, 0)) if isinstance(cuando, str) else cuando
        if b > a:
            subs.append((a, b, ov.bloque(txt, H * y, tam=46)))

    def cuadro_de(nombre, t):
        _, _, t0, dur, desde, _ = next(x for x in TOMAS if x[0] == nombre)
        return clips[nombre].cuadro(t=desde + min(max(t - t0, 0), dur - 1 / FPS))

    def toma(t):
        if t < T_TIT:
            return cuadro_de("colgador", t)
        if t < T_TIT + 0.45:
            return cortina(cuadro_de("colgador", t), titulo, (t - T_TIT) / 0.45)
        if t < T_TIT_FIN:
            return titulo
        for n, _, t0, dur, _, _ in TOMAS[1:5]:
            fin_toma = t0 + dur + (CONGELA[1] - CONGELA[0] if n == "terraza" else 0)
            if t0 <= t < fin_toma:
                return cuadro_de(n, t)
        if t < T_FIN + 0.45:
            return cortina(cuadro_de("panel", t), fin, (t - T_FIN) / 0.45)
        if t < T_GANCHO:
            return fin
        return cuadro_de("gancho", t)

    def capas(t, img):
        img = img.convert("RGBA")

        def pon(c, t0, t1, fade=0.15):
            if t0 <= t < t1:
                img.alpha_composite(con_alfa(c, min(1, (t - t0) / fade, (t1 - t) / fade)))

        pon(nombre_short, 0.3, 2.6)
        pon(flashback, 8.1, 12.2)
        pon(recuento, 23.0, T_FIN)
        for a, b, c in subs:
            pon(c, a, b)
        for k, t0, t1, y in (("D", 6.55, 7.6, 0.30), ("E", CONGELA[0], CONGELA[1], 0.45)):
            if t0 <= t < t1:
                u = t - t0
                esc = max(1.0, 1.6 - 5 * u)
                tb = timbres[k]
                tb = tb.resize((int(tb.width * esc * 0.8), int(tb.height * esc * 0.8)))
                tb = con_alfa(tb, min(1, u / 0.06, (t1 - t) / 0.15))
                img.alpha_composite(tb, ((W - tb.width) // 2, int(H * y) - tb.height // 2))
        # destello blanco que funde la lentejuela con el recuerdo
        for tf in (FLARE, FLASH_TERRAZA):
            if tf - 0.12 <= t < tf + 0.25:
                a = 1 - abs(t - tf) / (0.12 if t < tf else 0.25)
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 240, int(255 * max(0, a)))))
        if CONGELA[0] <= t < CONGELA[1]:
            p = suave((t - CONGELA[0]) / 0.5)
            ImageDraw.Draw(img).arc(CIRCULO, 200, 200 + 380 * p, fill=CORAL + (255,), width=12)
        pon(rotulo, CONGELA[0] - 1.0, CONGELA[1])
        # recuento: los dos post-its se clavan sobre el panel
        for k, (txt, t0, x, y, rot, col) in enumerate(((["1 Blusa", "Colomba", "30/11"], 24.6, 70, 330, -5, (255, 236, 140)),
                                                       (["1 Short", "Andrea", "8/12"], 25.3, 640, 380, 5, (255, 190, 200)))):
            if t0 <= t < T_FIN:
                esc = max(1.0, 1.35 - 2.2 * (t - t0))
                n = post_it(txt, 360, col).rotate(rot, expand=True, resample=Image.BICUBIC)
                n = n.resize((int(n.width * esc), int(n.height * esc)))
                img.alpha_composite(sombra(n, 12, 90), (x + 10, y + 14))
                img.alpha_composite(n, (x, y))
        if t >= T_NOTI:
            u = suave((t - T_NOTI) / 0.3)
            img.alpha_composite(con_alfa(noti, u), (30, int(H * 0.09 - 80 * (1 - u))))
        return img.convert("RGB")

    return toma, capas


CIRCULO = [280, 960, 860, 1440]


def render():
    salida = os.path.join(AQUI, "armado", "cap3_video.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        toma, capas = construir(tmp)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                              "-preset", "medium", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            t = i / FPS
            p.stdin.write(capas(t, toma(t)).tobytes())
        p.stdin.close()
        p.wait()
    return salida


if __name__ == "__main__":
    print(render())
