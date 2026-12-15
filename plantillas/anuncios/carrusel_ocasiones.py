"""Tarjetas 4:5 (1080x1350) para el carrusel «un look por ocasión».
Uso: python3 carrusel_ocasiones.py SALIDA FUENTES foto1:texto1 foto2:texto2 ...
La foto entera cabe en alto; los lados se rellenan con la misma foto desenfocada."""
import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance, ImageOps
import os
W, H = 1080, int(os.environ.get("ALTO", "1350"))  # ALTO=1080 para tarjetas 1:1
BANDA = 150 if H > 1080 else 120
out, fuentes, pares = sys.argv[1], sys.argv[2], sys.argv[3:]
for n, par in enumerate(pares, 1):
    ruta, texto = par.split(":", 1)
    im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    fondo = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(40))
    fondo = ImageEnhance.Brightness(fondo).enhance(1.02)
    alto = H - BANDA
    fg = im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS)
    fg = fg.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    # relleno lateral: se estiran las columnas del borde (la pared es lisa) y se funde la costura
    x0 = (W - fg.width) // 2
    izq = fg.crop((0, 0, 12, alto)).resize((x0 + 40, alto), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    der = fg.crop((fg.width - 12, 0, fg.width, alto)).resize((W - x0 - fg.width + 40, alto), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    lienzo = Image.new("RGB", (W, H))
    lienzo.paste(izq, (0, BANDA)); lienzo.paste(der, (x0 + fg.width - 40, BANDA))
    masc = Image.new("L", fg.size, 255); dm = ImageDraw.Draw(masc)
    for i in range(40):
        v = int(255 * i / 40); dm.line([(i, 0), (i, alto)], fill=v); dm.line([(fg.width - 1 - i, 0), (fg.width - 1 - i, alto)], fill=v)
    lienzo.paste(fg, (x0, BANDA), masc)
    # tono cálido suave, como el carrusel H
    r, g, b = lienzo.split()
    r = r.point(lambda v: min(255, int(v * 1.03))); b = b.point(lambda v: int(v * 0.97))
    lienzo = Image.merge("RGB", (r, g, b))
    d = ImageDraw.Draw(lienzo)
    f = ImageFont.truetype(f"{fuentes}/Cormorant.ttf", 58)
    t = " ".join(texto.upper())
    w = d.textlength(t, font=f)
    d.rectangle([0, 0, W, BANDA], fill=(246, 242, 235))
    d.text(((W - w) / 2, (BANDA - 66) / 2), t, font=f, fill=(30, 27, 26))
    lienzo.save(f"{out}/{n:02d}{os.environ.get('SUFIJO', '')}.jpg", quality=92)
    print(f"{out}/{n:02d}.jpg", fg.size)
