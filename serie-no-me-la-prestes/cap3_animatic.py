"""Capítulo 3 · animatics de las opciones A y C (0 créditos).

Usa fotos ya aprobadas como imagen PROVISORIA y una etiqueta que describe la toma nueva
que la reemplazará. Sirve para aprobar ritmo, montaje, textos y tiempos antes de generar.

    python3 cap3_animatic.py A
    python3 cap3_animatic.py C

Variables de entorno:
    CAP3_FOTOS  carpeta con las fotos del cap. 2 (01..10 y N1..N4) y la referencia del short
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import cap2 as c2  # noqa: E402
from cap2 import (CORAL, MORADO, H, W, FPS, Fija, Panel, calido, con_alfa, cortina, fuente,  # noqa: E402
                  post_it, sombra, suave, timbre)

ov = c2.ov
FOTOS = os.environ.get("CAP3_FOTOS", os.path.join(AQUI, "fotos_cap3"))
NUEVAS = os.environ.get("CAP3_NUEVAS", os.path.join(AQUI, "fotos_cap3_nuevas"))
SIN_ETIQUETAS = True  # las fotos ya son las reales
AUDIO = os.path.join(AQUI, "audio_cap2")
Y_SUB = c2.Y_SUB
Y_SUB_TERRAZA = 0.81  # en la terraza el subtítulo va bajo el short, para no taparlo


def F(n):
    return os.path.join(FOTOS, n)


# ---------- piezas nuevas ----------
def etiqueta(n, texto):
    """Etiqueta de animatic: qué toma nueva reemplaza a la imagen provisoria."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = fuente("OpenSans-SemiBold.ttf", 28)
    f2 = fuente("OpenSans-Regular.ttf", 28)
    lineas = texto.split("\n")
    alto = 52 + 38 * len(lineas)
    ancho = max([d.textlength(f"TOMA {n} · IMAGEN PROVISORIA", font=f1)] +
                [d.textlength(ln, font=f2) for ln in lineas]) + 48
    d.rounded_rectangle([30, 150, 30 + ancho, 150 + alto], radius=18, fill=(20, 20, 24, 200))
    d.text((54, 166), f"TOMA {n} · IMAGEN PROVISORIA", font=f1, fill=(255, 170, 175))
    for i, ln in enumerate(lineas):
        d.text((54, 206 + 38 * i), ln, font=f2, fill=(240, 240, 240))
    return im


def notificacion(nombre, inicial, lineas):
    """Notificación grande y centrada (en el cap. 2 quedó muy chica)."""
    im = Image.new("RGBA", (W - 60, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width, im.height], radius=54, fill=(245, 243, 246, 248))
    d.ellipse([38, 60, 178, 200], fill=MORADO)
    fc = fuente("OpenSans-SemiBold.ttf", 66)
    d.text((108 - fc.getlength(inicial) / 2, 84), inicial, font=fc, fill="white")
    d.text((214, 48), nombre, font=fuente("OpenSans-SemiBold.ttf", 50), fill=(30, 30, 30))
    d.text((im.width - 150, 56), "ahora", font=fuente("OpenSans-Regular.ttf", 36), fill=(130, 130, 130))
    for i, ln in enumerate(lineas):
        d.text((214, 122 + 58 * i), ln, font=fuente("OpenSans-Regular.ttf", 48), fill=(40, 40, 40))
    return im


def cinta(img, t):
    """Cinta coral de escena del crimen que cruza el cuadro."""
    capa = Image.new("RGBA", (int(W * 1.8), 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rectangle([0, 0, capa.width, 120], fill=CORAL + (240,))
    d.rectangle([0, 8, capa.width, 14], fill=(255, 220, 220, 255))
    d.rectangle([0, 106, capa.width, 112], fill=(255, 220, 220, 255))
    f = fuente("OpenSans-SemiBold.ttf", 52)
    x = -int(160 * t)
    while x < capa.width:
        d.text((x, 28), "NO ME LA PRESTES  ·", font=f, fill="white")
        x += int(f.getlength("NO ME LA PRESTES  ·")) + 30
    out = img.convert("RGBA")
    for ang, y in ((-24, 0.46), (18, 0.60)):
        r = capa.rotate(ang, expand=True, resample=Image.BICUBIC)
        out.alpha_composite(sombra(r, 10, 90), ((W - r.width) // 2 + 8, int(H * y) - r.height // 2 + 12))
        out.alpha_composite(r, ((W - r.width) // 2, int(H * y) - r.height // 2))
    return out.convert("RGB")


def reloj(hora):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = fuente("OpenSans-SemiBold.ttf", 120)
    w = d.textlength(hora, font=f)
    d.rounded_rectangle([(W - w) / 2 - 40, H * 0.15 - 20, (W + w) / 2 + 40, H * 0.15 + 160], radius=20,
                        fill=(15, 15, 18, 215))
    d.text(((W - w) / 2, H * 0.15), hora, font=f, fill=(255, 90, 100))
    return im


def pantalla_final(pregunta, premio, proximo, ganadora):
    fin = Image.new("RGBA", (W, H), CORAL + (255,))
    ov.trazos_A(fin)
    fin.alpha_composite(ov.bloque(pregunta, H * 0.27, tam=104, fuente=ov.SCRIPT, caja=None, interlinea=1.12))
    fin.alpha_composite(ov.bloque(["Etiquétala en los comentarios", "y participa por un"], H * 0.47, tam=44))
    fin.alpha_composite(ov.titulo([premio], H * 0.56, tam=52, caja=None))
    fin.alpha_composite(ov.bloque([proximo], H * 0.635, tam=34, caja=None, color=(255, 255, 255, 220)))
    fin.alpha_composite(ov.bloque([ganadora], H * 0.675, tam=30, caja=None, color=(255, 255, 255, 200)))
    ov.logo_secundario(fin, 560, H * 0.73)
    return fin.convert("RGB")


def panel_recuento(panel, notas, t):
    """El panel con los post-its del recuento que se clavan uno a uno."""
    E = Panel.E
    img = panel.ventana(100 * E, 380 * E, 100 * E + W * E * 0.8, 380 * E + H * E * 0.8).convert("RGBA")
    pos = [(90, 640, -5, (255, 236, 140)), (560, 720, 4, (255, 190, 200))]
    d = ImageDraw.Draw(img)
    puestos = []
    for k, (txt, t0) in enumerate(notas):
        if t < t0:
            continue
        x, y, rot, col = pos[k]
        u = t - t0
        esc = max(1.0, 1.35 - 2.2 * u)
        n = post_it(txt, 420, col).rotate(rot, expand=True, resample=Image.BICUBIC)
        n = n.resize((int(n.width * esc), int(n.height * esc)))
        cx, cy = x + 210, y + 210
        img.alpha_composite(sombra(n, 12, 90), (cx - n.width // 2 + 10, cy - n.height // 2 + 14))
        img.alpha_composite(n, (cx - n.width // 2, cy - n.height // 2))
        puestos.append((cx, y + 30))
    if len(puestos) == 2:  # hilo coral entre los dos post-its
        p = suave((t - notas[1][1] - 0.2) / 0.5)
        (x0, y0), (x1, y1) = puestos
        d.line([(x0, y0), (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)], fill=CORAL, width=10)
    for cx, cy in puestos:
        d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(200, 30, 50))
    return img.convert("RGB")


# ---------- guiones ----------
def guion(op):
    N = lambda n: os.path.join(NUEVAS, n)  # noqa: E731
    s = {k: Fija(r, g) for k, r, g in (
        ("colgador", N("01.jpg"), None), ("frente", N("02.jpg"), None), ("lentejuela", N("03.jpg"), None),
        ("sofa", N("04.jpg"), calido), ("frente_risa", N("05.jpg"), None), ("terraza", N("06.jpg"), None),
        ("guantes", N("07.jpg"), None), ("sale", N("08.jpg"), calido), ("regadera", N("09.jpg"), calido),
        ("llaves", N("10.jpg"), None))}
    flash_img = s["sofa"] if op == "A" else s["sale"]
    panel = Panel({"A": Image.open(N("04.jpg" if op == "A" else "08.jpg")).convert("RGB"),
                   "B": Image.open(F("09_cata_sara.png")).convert("RGB"),
                   "C": Image.open(F("08_cata_once.png")).convert("RGB")})
    titulo = ov.tarjeta_titulo("Capítulo 3")
    fin = pantalla_final(["¿Quién te pide ropa", "en el peor momento?"], "Short Lentejuelas Andrea",
                         "Cap. 4 · jueves 10 de diciembre · 20:00", "Ganadora del cap. 2: @por_confirmar")
    noti = notificacion("Mamá", "M", ["Once navideña en mi casa", "Vengan lindas las dos."])
    timbres = {k: timbre(f"PRUEBA {k}") for k in "DE"}
    rotulo = ov.bloque(["Short Lentejuelas Andrea · aureliatienda.cl"], H * 0.17, tam=40, caja=CORAL)
    nombre_short = ov.titulo(["short lentejuelas andrea"], H * 0.17, tam=44)
    flashback = ov.etiqueta_flashback()

    if op == "A":
        DUR = 30.5
        T_TIT, T_LEN, T_PAN, T_FB, T_PRE, T_TER, T_REC, T_FIN, T_NOT = 4.4, 5.6, 7.6, 8.4, 12.8, 15.4, 19.2, 24.0, 29.0
        subs = [(0.2, 2.5, ["Hoy salgo con mi", "short de lentejuelas…"]), (2.7, 4.3, ["…¿Y mi short?"]),
                (8.6, 10.6, ["Cata: «¿Me prestas el", "short para Año Nuevo?»"]),
                (10.7, 12.7, ["Sí, sí, llévatelo…"]), (13.0, 15.3, ["…Ah. En ese momento."]),
                (16.0, 19.0, ["Y ni siquiera es Año Nuevo."], Y_SUB_TERRAZA),
                (19.6, 23.8, ["Recuento: una blusa, un short…", "y contando."])]
        etiquetas = [(0, 2.6, 1, "Clóset abierto: tu mano va al colgador\ndel short y está vacío; se mece. (animada)"),
                     (2.6, 4.4, 2, "Tú frente al clóset, con la Blusa Pili,\nlevantando una ceja, divertida. (animada)"),
                     (T_LEN, T_PAN, 4, "Macro: una lentejuela brillando\nen la palma de tu mano."),
                     (T_FB, T_PRE, 6, "Tú en el sillón con cabritas, sin mirar;\nla Cata asomada en la puerta. (animada)"),
                     (T_PRE, T_TER, 7, "Presente: mano en la frente,\nriéndote de ti misma. (animada)"),
                     (T_TER, T_REC, 8, "La Cata en una terraza de noche,\nbrindando con el Short Andrea.")]
        sfx = [("whoosh", 4.35, 0.8), ("timbre", 5.75, 1.0), ("chinche", 7.65, 1.0), ("whoosh", 8.0, 0.6),
               ("obturador", 15.4, 0.8), ("timbre", 16.7, 1.0), ("chinche", 19.9, 1.0), ("plumon", 21.0, 0.9),
               ("whoosh", 23.95, 0.8), ("notificacion", 29.0, 0.9)]
        musica = [(0.0, 1.6, 0.0, 0.36), (24.0, 39.5, 12.9, 0.36)]
        notas = [(["1 Blusa", "Colomba", "30/11"], 19.6), (["1 Short", "Andrea", "8/12"], 21.0)]
    else:
        DUR = 30.7
        T_TIT, T_FB, T_FB2, T_PRE, T_TER, T_REC, T_FIN, T_NOT = 3.4, 4.6, 8.0, 11.8, 15.4, 19.4, 24.2, 29.2
        subs = [(0.2, 1.8, ["Desapareció mi", "short de lentejuelas."]),
                (1.9, 3.3, ["Hay que reconstruir", "los hechos."]),
                (4.9, 7.9, ["Nueve de la mañana: salgo a trabajar.", "El short, en su lugar."]),
                (8.2, 11.6, ["Nueve y cinco: llega la Cata", "a «regar las plantas»."]),
                (12.0, 13.4, ["¿Cómo entró?"]), (13.5, 15.3, ["…Ah. Yo le pasé las llaves."]),
                (16.0, 19.2, ["Y ni siquiera es Año Nuevo."], Y_SUB_TERRAZA),
                (19.7, 24.0, ["Recuento: la blusa, desde el treinta.", "El short, desde hoy."])]
        etiquetas = [(0, T_TIT, 1, "Tu clóset abierto con la cinta coral;\ntú con guantes apuntando al colgador vacío. (animada)"),
                     (T_FB, T_FB2, 3, "Flashback: sales de la casa en la mañana;\nel short colgado en su lugar."),
                     (T_FB2, T_PRE, 4, "Flashback: la Cata entra con una regadera\ny mira hacia el clóset. (animada)"),
                     (T_PRE, T_TER, 5, "Presente: mano en la frente, riéndote,\ncon las llaves en la otra mano. (animada)"),
                     (T_TER, T_REC, 6, "La Cata en una terraza de noche,\nbrindando con el Short Andrea.")]
        sfx = [("whoosh", 3.35, 0.8), ("whoosh", 4.5, 0.6), ("timbre", 8.6, 1.0), ("obturador", 15.4, 0.8),
               ("timbre", 16.7, 1.0), ("chinche", 19.9, 1.0), ("plumon", 21.2, 0.9), ("whoosh", 24.15, 0.8),
               ("notificacion", 29.2, 0.9)]
        musica = [(0.0, 8.0, 0.0, 0.36), (24.0, 39.5, 12.0, 0.36)]
        notas = [(["Blusa", "Colomba", "desde 30/11"], 19.7), (["Short", "Andrea", "desde hoy"], 21.2)]

    CONG = T_TER + 1.2  # la terraza se congela y aparece el círculo
    etq = [(a, b, etiqueta(n, txt)) for a, b, n, txt in etiquetas]
    sub_img = [(x[0], x[1], ov.bloque(x[2], H * (x[3] if len(x) > 3 else Y_SUB), tam=46)) for x in subs]

    def kb(f, t0, t1, t, z0=1.0, z1=1.08, cx=0.5, cy=0.45):
        u = (t - t0) / max(t1 - t0, 0.01)
        return f.cuadro(z=z0 + (z1 - z0) * u, cx=cx, cy=cy)

    def toma(t):
        if op == "A":
            if t < 2.6:
                return kb(s["colgador"], 0, 2.6, t, 1.0, 1.1, 0.45, 0.4)
            if t < T_TIT:
                return kb(s["frente"], 2.6, T_TIT, t, 1.0, 1.06, 0.5, 0.35)
            if t < T_TIT + 0.5:
                return cortina(s["frente"].cuadro(z=1.06, cx=0.5, cy=0.35), titulo, (t - T_TIT) / 0.5)
            if t < T_LEN:
                return titulo
            if t < T_PAN:  # macro de lentejuela (provisoria: el short de referencia)
                return kb(s["lentejuela"], T_LEN, T_PAN, t, 1.0, 1.15, 0.5, 0.55)
            if t < T_FB:
                return panel.entrada("A", (t - T_PAN) / (T_FB - T_PAN))
            if t < T_PRE:
                return kb(flash_img, T_FB, T_PRE, t, 1.0, 1.08, 0.5, 0.4)
            if t < T_TER:
                return kb(s["frente_risa"], T_PRE, T_TER, t, 1.0, 1.06, 0.5, 0.35)
        else:
            if t < T_TIT:
                return cinta(kb(s["guantes"], 0, T_TIT, t, 1.0, 1.08, 0.5, 0.4), t)
            if t < T_TIT + 0.5:
                a = cinta(s["guantes"].cuadro(z=1.08, cx=0.5, cy=0.4), T_TIT)
                return cortina(a, titulo, (t - T_TIT) / 0.5)
            if t < T_FB:
                return titulo
            if t < T_FB2:
                return kb(s["sale"], T_FB, T_FB2, t, 1.0, 1.08, 0.5, 0.45)
            if t < T_PRE:
                return kb(s["regadera"], T_FB2, T_PRE, t, 1.0, 1.08, 0.5, 0.5)
            if t < T_TER:
                return kb(s["llaves"], T_PRE, T_TER, t, 1.0, 1.06, 0.5, 0.4)
        if t < T_REC:
            return kb(s["terraza"], T_TER, T_REC, min(t, CONG), 1.0, 1.10, 0.4, 0.62)
        if t < T_FIN:
            return panel_recuento(panel, notas, t)
        if t < T_FIN + 0.5:
            return cortina(panel_recuento(panel, notas, T_FIN), fin, (t - T_FIN) / 0.5)
        if t < T_NOT:
            return fin
        img = Image.new("RGBA", (W, H), (8, 8, 10, 255))
        u = suave((t - T_NOT) / 0.3)
        img.alpha_composite(con_alfa(noti, u), (30, int(H * 0.42 - 80 * (1 - u))))
        return img.convert("RGB")

    def capas(t, img):
        img = img.convert("RGBA")

        def pon(c, t0, t1, fade=0.15):
            if t0 <= t < t1:
                img.alpha_composite(con_alfa(c, min(1, (t - t0) / fade, (t1 - t) / fade)))

        for a, b, c in sub_img:
            pon(c, a, b)
        if op == "A":
            pon(nombre_short, 0.3, 2.5)
            pon(flashback, T_FB + 0.2, T_PRE)
            estampas = [("D", T_LEN + 0.15, T_PAN), ("E", CONG, T_REC)]
            flashes = [T_TER]
        else:
            pon(nombre_short, 0.3, 1.9)
            pon(flashback, T_FB + 0.2, T_PRE)
            pon(reloj("09:00"), T_FB + 0.3, T_FB2)
            pon(reloj("09:05"), T_FB2 + 0.2, T_PRE)
            estampas = [("D", T_FB2 + 0.6, T_PRE), ("E", CONG, T_REC)]
            flashes = [T_TER]
        for k, t0, t1 in estampas:
            if t0 <= t < t1:
                u = t - t0
                esc = max(1.0, 1.6 - 5 * u)
                tb = timbres[k]
                tb = tb.resize((int(tb.width * esc * 0.8), int(tb.height * esc * 0.8)))
                tb = con_alfa(tb, min(1, u / 0.06, (t1 - t) / 0.15))
                img.alpha_composite(tb, ((W - tb.width) // 2, int(H * (0.30 if k == "D" else 0.45)) - tb.height // 2))
        for tf in flashes:
            if tf <= t < tf + 0.2:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - tf) / 0.2)))))
        if CONG <= t < T_REC:  # círculo coral sobre el short
            p = suave((t - CONG) / 0.6)
            ImageDraw.Draw(img).arc([280, 960, 860, 1440], 200, 200 + 380 * p, fill=CORAL + (255,), width=12)
        pon(rotulo, CONG + 0.4, T_REC)
        if not SIN_ETIQUETAS:
            for a, b, c in etq:
                pon(c, a, b, fade=0.05)
        return img.convert("RGB")

    return DUR, toma, capas, sfx, musica


def render(op):
    DUR, toma, capas, sfx, musica = guion(op)
    os.makedirs(os.path.join(AQUI, "armado"), exist_ok=True)
    mudo = os.path.join(AQUI, "armado", f"_cap3{op}_mudo.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "22",
                          "-preset", "medium", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        t = i / FPS
        p.stdin.write(capas(t, toma(t)).tobytes())
    p.stdin.close()
    p.wait()
    # banda provisoria: música y efectos del cap. 2 (sin voz: la voz se graba al aprobar)
    ent, fil, et = [], [], []
    for k, (a, b, t, vol) in enumerate(musica):
        ent += ["-i", os.path.join(AUDIO, "musica_1.mp3")]
        fil.append(f"[{k + 1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, b - a - 0.3)}:d=0.3,"
                   f"aformat=channel_layouts=stereo,adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[m{k}]")
        et.append(f"[m{k}]")
    for j, (n, t, vol) in enumerate(sfx):
        k = len(musica) + j  # la entrada 0 es el video
        ent += ["-i", os.path.join(AUDIO, "sfx", f"{n}.mp3")]
        fil.append(f"[{k + 1}:a]aformat=channel_layouts=stereo,adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[e{j}]")
        et.append(f"[e{j}]")
    fil.append(f"{''.join(et)}amix=inputs={len(et)}:normalize=0,atrim=0:{DUR},volume=2.2,alimiter=limit=0.89[a]")
    salida = os.path.join(AQUI, "armado", f"cap3_animatic_{op}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, *ent, "-filter_complex", ";".join(fil),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(DUR),
                    salida], check=True)
    os.remove(mudo)
    return salida


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "A"))
