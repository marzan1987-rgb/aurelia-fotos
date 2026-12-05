"""Capítulo 2 · "Las pruebas" · montaje cuadro a cuadro (0 créditos).

Arma el reel completo con transiciones de marca: polaroid como puerta, cortina de hilo
coral, timbres de "PRUEBA", flash de cámara, círculo de plumón y gancho final.

Uso:
    python3 cap2.py animatic   # con fotos fijas (para aprobar el montaje)
    python3 cap2.py final      # usa clips animados de clips/cap2_*.mp4 si existen

Variables de entorno:
    CAP2_FOTOS  carpeta con las fotos (B_panel.png, N1..N4, 07/08/09 de la Cata)
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "marca"))
import overlays as ov  # noqa: E402

W, H, FPS = ov.W, ov.H, 30
CORAL = (231, 65, 82)
MORADO = (145, 60, 120)
MARCA = os.path.join(AQUI, "..", "marca")
FOTOS = os.environ.get("CAP2_FOTOS", os.path.join(AQUI, "fotos_cap2"))
CLIPS = os.path.join(AQUI, "clips")
DUR = 33.1
Y_SUB = 0.68  # zona segura de Reels: sobre el nombre de usuario y la descripción


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(MARCA, nombre), tam)


# ---------- fuentes de imagen ----------
class Fija:
    """Foto con movimiento lento de cámara (Ken Burns)."""

    def __init__(self, ruta, grado=None):
        im = Image.open(ruta).convert("RGB")
        r = max(W * 1.25 / im.width, H * 1.25 / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        self.im = grado(im) if grado else im

    def cuadro(self, z=1.0, cx=0.5, cy=0.5, **_):
        iw, ih = self.im.size
        s = min(iw / W, ih / H) / z
        cw, ch = W * s, H * s
        x = min(max(cx * iw - cw / 2, 0), iw - cw)
        y = min(max(cy * ih - ch / 2, 0), ih - ch)
        return self.im.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))


class Clip:
    """Clip animado: extrae cuadros a 30 fps y los entrega por tiempo."""

    def __init__(self, ruta, grado=None, tmp="/tmp"):
        self.dir = os.path.join(tmp, os.path.basename(ruta) + "_f")
        if not os.path.isdir(self.dir):
            os.makedirs(self.dir)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-vf",
                            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                            os.path.join(self.dir, "%04d.png")], check=True)
        self.n = len(os.listdir(self.dir))
        self.grado = grado

    def cuadro(self, t=0.0, **_):
        i = min(int(t * FPS), self.n - 1) + 1
        im = Image.open(os.path.join(self.dir, f"{i:04d}.png")).convert("RGB")
        return self.grado(im) if self.grado else im


def calido(im):
    """Grado de recuerdo: cálido, negros levantados (look polaroid)."""
    im = Image.blend(im, Image.new("RGB", im.size, (255, 170, 90)), 0.10)
    a = np.asarray(im).astype(np.float32)
    a = a * 0.92 + 14
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------- piezas gráficas ----------
def corcho(w, h, semilla=7):
    rng = np.random.default_rng(semilla)
    base = np.zeros((h, w, 3), np.float32) + np.array([176, 128, 84], np.float32)
    ruido = rng.normal(0, 1, (h // 3 + 1, w // 3 + 1)).astype(np.float32)
    ruido = np.asarray(Image.fromarray(((ruido * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h)))
    ruido = (ruido.astype(np.float32) - 128) / 128
    base += ruido[..., None] * np.array([38, 30, 22])
    grano = rng.random((h, w)) < 0.05
    base[grano] *= 0.62
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    # viñeta
    v = Image.radial_gradient("L").resize((w, h)).point(lambda p: int(p * 0.55))
    return Image.composite(Image.new("RGB", (w, h), (40, 25, 15)), im, v)


def polaroid(foto, ancho):
    """Polaroid con foto 3:4. Devuelve (imagen RGBA, caja de la foto dentro)."""
    m = int(ancho * 0.06)
    fw = ancho - 2 * m
    fh = int(fw * 4 / 3)
    alto = fh + m + int(ancho * 0.22)
    p = Image.new("RGBA", (ancho, alto), (250, 249, 245, 255))
    im = foto.copy()
    r = max(fw / im.width, fh / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - fw) // 2, (im.height - fh) // 2
    p.paste(im.crop((l, t, l + fw, t + fh)), (m, m))
    return p, (m, m, m + fw, m + fh)


def sombra(capa, radio=18, op=110):
    a = capa.split()[3].point(lambda v: op if v else 0).filter(ImageFilter.GaussianBlur(radio))
    s = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    s.putalpha(a)
    return s


def post_it(lineas, ancho=360, color=(255, 236, 140)):
    p = Image.new("RGBA", (ancho, ancho), color + (255,))
    d = ImageDraw.Draw(p)
    f = fuente("OpenSans-SemiBold.ttf", int(ancho * 0.13))
    y = ancho * 0.18
    for ln in lineas:
        w = d.textlength(ln, font=f)
        d.text(((ancho - w) / 2, y), ln, font=f, fill=(60, 40, 50))
        y += ancho * 0.19
    return p


class Panel:
    """El panel de corcho con las tres pruebas, a 2x para poder entrar en las polaroids."""

    E = 2

    def __init__(self, fotos):
        E = self.E
        self.im = corcho(W * E, H * E).convert("RGBA")
        self.cajas = {}
        pos = {"A": (110, 330, -4), "B": (600, 470, 5), "C": (300, 1060, -2)}
        anchos = {"A": 430, "B": 400, "C": 470}
        etiquetas = {"A": "PRUEBA A", "B": "PRUEBA B", "C": "PRUEBA C"}
        centros, capas = {}, []
        for k in "ABC":
            p, caja = polaroid(fotos[k], anchos[k] * E)
            d = ImageDraw.Draw(p)
            f = fuente("OpenSans-SemiBold.ttf", 30 * E)
            tw = d.textlength(etiquetas[k], font=f)
            d.text(((p.width - tw) / 2, caja[3] + 22 * E), etiquetas[k], font=f, fill=MORADO)
            x, y, rot = pos[k]
            x, y = x * E, y * E
            if k == "A":  # A queda recta: la cámara entra por ella
                self.cajas[k] = (x + caja[0], y + caja[1], x + caja[2], y + caja[3])
                capa = p
            else:
                capa = p.rotate(rot, expand=True, resample=Image.BICUBIC)
            capas.append((capa, x, y))
            centros[k] = (x + capa.width // 2, y + 26 * E)
        # el hilo coral va detrás de las fotos; las chinches, encima
        d = ImageDraw.Draw(self.im)
        pts = [centros["A"], centros["B"], centros["C"], centros["A"]]
        for a, b in zip(pts, pts[1:]):
            d.line([a, b], fill=CORAL, width=5 * E)
        for capa, x, y in capas:
            self.im.alpha_composite(sombra(capa), (x + 14 * E, y + 18 * E))
            self.im.alpha_composite(capa, (x, y))
        d = ImageDraw.Draw(self.im)
        for c in centros.values():
            d.ellipse([c[0] - 16 * E, c[1] - 16 * E, c[0] + 16 * E, c[1] + 16 * E], fill=(200, 30, 50))
            d.ellipse([c[0] - 7 * E, c[1] - 9 * E, c[0], c[1] - 2 * E], fill=(255, 150, 160))
        for txt, xy, col, rot in ((["DÍA 4", "¿Y la", "Colomba?"], (720, 120), (255, 236, 140), 6),
                                  (["30 NOV", "asado", "de la pega"], (80, 1660), (255, 190, 200), -5),
                                  (["¿Gift", "Card?"], (760, 1500), (190, 230, 210), 4)):
            n = post_it(txt, 300 * E // 2 + 60, col).rotate(rot, expand=True, resample=Image.BICUBIC)
            self.im.alpha_composite(sombra(n, 10, 90), (xy[0] * E + 8, xy[1] * E + 10))
            self.im.alpha_composite(n, (xy[0] * E, xy[1] * E))
        self.im = self.im.convert("RGB")

    def ventana(self, x0, y0, x1, y1):
        return self.im.resize((W, H), Image.BILINEAR, box=(x0, y0, x1, y1))

    def entrada(self, k, p):
        """p=0: panel completo; p=1: la ventana 9:16 cubre la foto de la polaroid k."""
        fx0, fy0, fx1, fy1 = self.cajas[k]
        fh = fy1 - fy0
        fw = fh * W / H
        cx = (fx0 + fx1) / 2
        dst = (cx - fw / 2, fy0, cx + fw / 2, fy1)
        src = (0, 0, W * self.E, H * self.E)
        e = suave(p) ** 1.6
        caja = [s + (t - s) * e for s, t in zip(src, dst)]
        return self.ventana(*caja)


def timbre(texto):
    f = fuente("OpenSans-SemiBold.ttf", 86)
    tr = 14
    w = int(sum(f.getlength(c) + tr for c in texto)) + 80
    im = Image.new("RGBA", (w, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 4, 166], radius=14, outline=CORAL + (235,), width=8)
    d.rounded_rectangle([18, 18, w - 18, 152], radius=8, outline=CORAL + (200,), width=3)
    x = 40
    for c in texto:
        d.text((x, 28), c, font=f, fill=CORAL + (240,))
        x += f.getlength(c) + tr
    # textura de tinta gastada
    a = np.asarray(im.split()[3]).astype(np.float32)
    rng = np.random.default_rng(3)
    a *= (rng.random(a.shape) > 0.12)
    im.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
    return im.rotate(-7, expand=True, resample=Image.BICUBIC)


def con_alfa(capa, a):
    if a >= 0.999:
        return capa
    c = capa.copy()
    c.putalpha(c.split()[3].point(lambda v: int(v * a)))
    return c


def cortina(a, b, p, grosor=16):
    """Cortina diagonal de hilo coral: de la imagen a a la b."""
    inc = 0.42
    x = -inc * H + p * (W + inc * H * 2)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x, 0), (x - inc * H, H), (-W, H), (-W, 0)], fill=255)
    out = Image.composite(b, a, m)
    d = ImageDraw.Draw(out)
    d.line([(x, 0), (x - inc * H, H)], fill=CORAL, width=grosor)
    d.line([(x + 10, 0), (x + 10 - inc * H, H)], fill=(255, 170, 175), width=3)
    return out


def notificacion():
    im = Image.new("RGBA", (W - 80, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width, im.height], radius=46, fill=(245, 243, 246, 245))
    d.ellipse([34, 50, 144, 160], fill=CORAL)
    fc = fuente("OpenSans-SemiBold.ttf", 52)
    d.text((89 - fc.getlength("C") / 2, 70), "C", font=fc, fill="white")
    d.text((172, 46), "Cata", font=fuente("OpenSans-SemiBold.ttf", 40), fill=(30, 30, 30))
    d.text((im.width - 120, 50), "ahora", font=fuente("OpenSans-Regular.ttf", 30), fill=(130, 130, 130))
    d.text((172, 106), "oye… ¿me prestas tu short", font=fuente("OpenSans-Regular.ttf", 38), fill=(40, 40, 40))
    d.text((172, 152), "de lentejuelas?", font=fuente("OpenSans-Regular.ttf", 38), fill=(40, 40, 40))
    return im


# ---------- guion de montaje ----------
def construir(modo, tmp):
    F = lambda n: os.path.join(FOTOS, n)  # noqa: E731

    def fuente_toma(clip, foto, grado=None):
        ruta = os.path.join(CLIPS, clip)
        if modo == "final" and os.path.exists(ruta):
            return Clip(ruta, grado, tmp)
        return Fija(F(foto), grado)

    s = {
        "N4": Fija(F("N4_general.png")),
        "N1": fuente_toma("cap2_N1_chinche.mp4", "N1_chinche.png"),
        "B": fuente_toma("cap2_B_panel.mp4", "B_panel.png"),
        "A": Fija(F("A_oficina.png"), calido),
        "PB": Fija(F("08_cata_once.png"), calido),
        "C": fuente_toma("cap2_C_sara.mp4", "09_cata_sara.png", calido),
        "N2": fuente_toma("cap2_N2_polaroid.mp4", "N2_polaroid.png"),
        "N3": fuente_toma("cap2_N3_alivio.mp4", "N3_alivio.png"),
    }
    panel = Panel({"A": Image.open(F("A_oficina.png")).convert("RGB"),
                   "B": Image.open(F("08_cata_once.png")).convert("RGB"),
                   "C": Image.open(F("09_cata_sara.png")).convert("RGB")})
    titulo = ov.tarjeta_titulo("Capítulo 2")
    fin = ov.pantalla_final(["¿Con qué amiga", "has compartido ropa?"], premio="Blusa Aurelia",
                            proximo="Cap. 3 · domingo 6 de diciembre · 20:00")
    sub = {}

    def subt(txt):
        k = tuple(txt)
        if k not in sub:
            sub[k] = ov.bloque(txt, H * Y_SUB, tam=46)
        return sub[k]

    caso = ov.titulo(["caso n°1 · día 4"], H * 0.17, tam=50)
    producto = ov.bloque(["Blusa Sara · aureliatienda.cl"], H * 0.17, tam=40, caja=CORAL)
    timbres = {k: timbre(f"PRUEBA {k}") for k in "ABC"}
    noti = notificacion()

    subtitulos = [
        (0.3, 2.5, ["Ya van cuatro días."]),
        (2.7, 4.3, ["Así que empecé", "a juntar pruebas."]),
        (6.7, 9.0, ["Prueba A: se la puso", "para ir a la pega."]),
        (9.15, 11.6, ["Prueba B:", "en la once de la tía."]),
        (11.75, 13.0, ["Y prueba C…"]),
        (13.1, 15.65, ["Esa no es mi Colomba.", "Es nueva."]),
        (15.7, 17.4, ["La compró con su", "tarjeta de regalo."]),
        (18.0, 20.25, ["¿Saben qué?", "Esto es buena noticia."]),
        (20.3, 21.8, ["Si ya tiene la suya…"]),
        (21.9, 24.4, ["…al fin me va a", "devolver la mía."]),
    ]
    # los tiempos reales salen de la mezcla de voz (mezcla_cap2.py escribe cap2_tiempos.json)
    ruta_t = os.path.join(AQUI, "cap2_tiempos.json")
    if os.path.exists(ruta_t):
        import json
        reales = json.load(open(ruta_t))["frases"]
        subtitulos = [(t0, t1, txt) for (t0, t1), (_, _, txt) in zip(reales, subtitulos)]
    CONGELA = 14.8
    VEL_C = 0.62  # la prueba C va más lenta: se congela de frente, mostrando la blusa
    N2_FOTO = (205, 773, 422, 1027)  # foto de la polaroid en la mano (coords 1080x1920)

    def toma(t):
        if t < 1.4:
            return s["N4"].cuadro(z=1.0 + 0.06 * t / 1.4, cx=0.55, cy=0.5, t=t)
        if t < 2.6:
            u = t - 1.4
            return s["N1"].cuadro(z=1.05 + 0.10 * u / 1.2, cx=0.62, cy=0.36, t=u)
        if t < 4.3:
            u = t - 2.6
            img = s["B"].cuadro(z=1.0 + 0.08 * u / 1.7, cx=0.42, cy=0.36, t=u)
            return img
        if t < 4.8:  # cortina al título
            a = s["B"].cuadro(z=1.08, cx=0.42, cy=0.36, t=1.7)
            return cortina(a, titulo, (t - 4.3) / 0.5)
        if t < 5.7:
            return titulo
        if t < 6.6:  # el panel y la entrada por la polaroid A
            u = (t - 5.7) / 0.9
            img = panel.entrada("A", max(0, (u - 0.25) / 0.75))
            if u > 0.82:
                img = Image.blend(img, s["A"].cuadro(z=1.0), (u - 0.82) / 0.18)
            return img
        if t < 9.0:
            u = t - 6.6
            return s["A"].cuadro(z=1.0 + 0.07 * u / 2.4, cx=0.5, cy=0.42)
        if t < 11.6:
            u = t - 9.0
            return s["PB"].cuadro(z=1.04 + 0.07 * u / 2.6, cx=0.55, cy=0.45)
        if t < 17.4:
            u = min(t, CONGELA) - 11.6
            return s["C"].cuadro(z=1.0 + 0.08 * u / 3.2, cx=0.5, cy=0.42, t=u * VEL_C)
        if t < 17.95:  # la prueba C se encoge hasta la polaroid en su mano
            u = suave((t - 17.4) / 0.45)
            c = s["C"].cuadro(z=1.08, cx=0.5, cy=0.42, t=(CONGELA - 11.6) * VEL_C)
            fondo = s["N2"].cuadro(z=1.0, cx=0.45, cy=0.40, t=0)
            x0, y0, x1, y1 = N2_FOTO
            bx = [0 + (x0 - 0) * u, 0 + (y0 - 0) * u, W + (x1 - W) * u, H + (y1 - H) * u]
            ww, hh = int(bx[2] - bx[0]), int(bx[3] - bx[1])
            lienzo = fondo.copy() if u > 0.05 else c.copy()
            m = int(max(ww, hh) * 0.06 * u)
            marco = Image.new("RGB", (ww + 2 * m, hh + 2 * m + int(m * 2.2)), (250, 249, 245))
            marco.paste(c.resize((ww, hh)), (m, m))
            lienzo.paste(marco, (int(bx[0]) - m, int(bx[1]) - m))
            if u > 0.75:
                lienzo = Image.blend(lienzo, fondo, (u - 0.75) / 0.25)
            return lienzo
        if t < 20.0:
            u = t - 17.95
            return s["N2"].cuadro(z=1.0 + 0.06 * u / 2.05, cx=0.45, cy=0.40, t=u)
        if t < 24.6:
            u = t - 20.0
            return s["N3"].cuadro(z=1.0 + 0.08 * u / 4.6, cx=0.55, cy=0.35, t=u)
        if t < 26.2:  # remate: el post-it de la devolución se cae
            u = t - 24.6
            E = Panel.E
            img = panel.ventana(150 * E, 500 * E, 150 * E + W * E * 0.72, 500 * E + H * E * 0.72).convert("RGBA")
            nota = post_it(["DEVOLUCIÓN:", "¡pronto!"], 420, (255, 190, 200))
            if u < 0.12:
                esc = 1.4 - 3.3 * u
            else:
                esc = 1.0
            caida = max(0.0, u - 0.75) / 0.85
            ang = 4 + 70 * caida ** 1.5
            n = nota.resize((int(420 * esc), int(420 * esc))).rotate(ang, expand=True, resample=Image.BICUBIC)
            x = 560 - n.width // 2 + int(120 * caida)
            y = 380 - n.height // 2 + int(1900 * caida ** 2)
            img.alpha_composite(sombra(n, 12, 90), (x + 10, y + 14))
            img.alpha_composite(n, (x, y))
            return img.convert("RGB")
        if t < 26.7:
            u = t - 24.6
            E = Panel.E
            a = panel.ventana(150 * E, 500 * E, 150 * E + W * E * 0.72, 500 * E + H * E * 0.72)
            return cortina(a, fin, (t - 26.2) / 0.5)
        if t < 31.6:
            return fin
        img = Image.new("RGBA", (W, H), (8, 8, 10, 255))
        u = suave((t - 31.75) / 0.25)
        img.alpha_composite(con_alfa(noti, u), (40, int(H * 0.42 - 60 * (1 - u))))
        return img.convert("RGB")

    def capas(t, img):
        img = img.convert("RGBA")

        def pon(c, t0, t1, fade=0.15):
            if t0 <= t < t1:
                a = min(1, (t - t0) / fade, (t1 - t) / fade)
                img.alpha_composite(con_alfa(c, a))

        pon(caso, 1.5, 4.25)
        for t0, t1, txt in subtitulos:
            pon(subt(txt), t0, t1)
        for k, t0, t1 in (("A", 6.75, 9.0), ("B", 9.15, 11.6), ("C", 11.75, 13.0)):
            if t0 <= t < t1:
                u = t - t0
                esc = max(1.0, 1.6 - 5 * u)
                tb = timbres[k]
                tb = tb.resize((int(tb.width * esc * 0.8), int(tb.height * esc * 0.8)))
                tb = con_alfa(tb, min(1, u / 0.06, (t1 - t) / 0.15))
                img.alpha_composite(tb, ((W - tb.width) // 2, int(H * 0.54) - tb.height // 2))
        # flash de cámara entre pruebas
        for tf in (9.0, 11.6):
            if tf <= t < tf + 0.2:
                a = 1 - (t - tf) / 0.2
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * a))))
        # círculo de plumón sobre la Blusa Sara
        if CONGELA <= t < 17.4:
            p = suave((t - CONGELA) / 0.6)
            d = ImageDraw.Draw(img)
            caja = [150, 640, 960, 1380]
            d.arc(caja, 200, 200 + 380 * p, fill=CORAL + (255,), width=12)
        pon(producto, 15.4, 17.35)
        return img.convert("RGB")

    return toma, capas


def render(modo):
    import tempfile
    os.makedirs(os.path.join(AQUI, "armado"), exist_ok=True)
    salida = os.path.join(AQUI, "armado", "cap2_video.mp4" if modo == "final" else f"cap2_{modo}.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        toma, capas = construir(modo, tmp)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-t", str(DUR),
                              "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264",
                              "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac",
                              salida], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            t = i / FPS
            p.stdin.write(capas(t, toma(t)).tobytes())
        p.stdin.close()
        p.wait()
    return salida


if __name__ == "__main__":
    print(render(sys.argv[1] if len(sys.argv) > 1 else "animatic"))
