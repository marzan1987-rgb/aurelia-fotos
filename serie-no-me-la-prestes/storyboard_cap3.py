import sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cap3_animatic as c
from PIL import Image, ImageDraw, ImageFont
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'marca') + '/'
fb = ImageFont.truetype(M + 'OpenSans-SemiBold.ttf', 24); fr = ImageFont.truetype(M + 'OpenSans-Regular.ttf', 21)
ft = ImageFont.truetype(M + 'OpenSans-SemiBold.ttf', 44)
SEC = {
 'A': ('Opción A · "¿En qué momento?" · 30,5 s', [
  (1.3, '0,0–2,6', 'Colgador vacío', 'VO: "Hoy salgo con mi short\nde lentejuelas…"'),
  (3.5, '2,6–4,4', 'Tú frente al clóset', 'VO: "…¿Y mi short?"'),
  (5.2, '4,4–5,6', 'Cortina y título', 'Whoosh'),
  (6.9, '5,6–7,6', 'La lentejuela', 'Timbre PRUEBA D'),
  (8.15, '7,6–8,4', 'Entrada por la polaroid', 'Chinche + whoosh'),
  (10.5, '8,4–12,8', 'Flashback: el sillón', 'Cata: «¿Me prestas…?»\nVO: "Sí, sí, llévatelo…"'),
  (14.0, '12,8–15,4', 'Mano en la frente', 'VO: "…Ah. En ese momento."'),
  (17.6, '15,4–19,2', 'La Cata en la terraza', 'Flash · PRUEBA E · círculo\nVO: "Y ni siquiera es Año Nuevo."'),
  (22.5, '19,2–24,0', 'Recuento en el panel', 'VO: "Recuento: una blusa,\nun short… y contando."'),
  (26.5, '24,0–29,0', 'Pantalla final', 'Concurso + ganadora cap. 2'),
  (29.9, '29,0–30,5', 'Gancho: la mamá', 'Notificación: abre el cap. 4')]),
 'C': ('Opción C · "La reconstrucción" · 30,7 s', [
  (1.6, '0,0–3,4', 'Escena del crimen', 'VO: "Desapareció mi short…\nHay que reconstruir los hechos."'),
  (4.1, '3,4–4,6', 'Cortina y título', 'Whoosh'),
  (6.4, '4,6–8,0', 'Flashback 09:00', 'VO: "Nueve de la mañana:\nsalgo a trabajar…"'),
  (10.0, '8,0–11,8', 'Flashback 09:05', 'PRUEBA D\nVO: "Nueve y cinco: llega la Cata…"'),
  (13.8, '11,8–15,4', 'Las llaves', 'VO: "¿Cómo entró? …Ah.\nYo le pasé las llaves."'),
  (17.6, '15,4–19,4', 'La Cata en la terraza', 'Flash · PRUEBA E · círculo\nVO: "Y ni siquiera es Año Nuevo."'),
  (22.5, '19,4–24,2', 'Recuento en el panel', 'VO: "Recuento: la blusa, desde\nel treinta. El short, desde hoy."'),
  (26.7, '24,2–29,2', 'Pantalla final', 'Concurso + ganadora cap. 2'),
  (30.1, '29,2–30,7', 'Gancho: la mamá', 'Notificación: abre el cap. 4')])}
op = sys.argv[1]
tit, tomas = SEC[op]
D, toma, capas, _, _ = c.guion(op)
cw, ch, cols = 300, 533, 4
rows = (len(tomas) + cols - 1) // cols
S = Image.new('RGB', (cw * cols + 30 * (cols + 1), 110 + rows * (ch + 150)), (250, 248, 245)); d = ImageDraw.Draw(S)
d.text((30, 30), 'Capítulo 3 · ' + tit, font=ft, fill=(145, 60, 120))
for i, (t, tc, nombre, nota) in enumerate(tomas):
    x = 30 + (i % cols) * (cw + 30); y = 110 + (i // cols) * (ch + 150)
    S.paste(capas(t, toma(t)).resize((cw, ch)), (x, y))
    d.text((x, y + ch + 8), f'{i + 1}. {nombre}', font=fb, fill=(231, 65, 82))
    d.text((x, y + ch + 38), tc + ' s', font=fr, fill=(110, 110, 110))
    for k, ln in enumerate(nota.split('\n')):
        d.text((x, y + ch + 66 + 25 * k), ln, font=fr, fill=(40, 40, 40))
S.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'storyboard', f'cap3_secuencia_{op}.jpg'), quality=85)
