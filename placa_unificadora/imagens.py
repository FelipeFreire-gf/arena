"""Gera as imagens e o PDF de montagem da placa unificadora."""
from PIL import Image, ImageChops
import modelo as M
import layout  # noqa
import render

M.check()
out = []
for view, name in (("top", "placa_vista_de_cima.png"), ("bottom", "placa_vista_de_baixo.png")):
    render.render(name, view, S=20)
    im = Image.open(name).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    bb = ImageChops.difference(im, bg).getbbox()
    im = im.crop((max(0, bb[0] - 30), max(0, bb[1] - 30), min(im.width, bb[2] + 30), min(im.height, bb[3] + 30)))
    im.save(name)
    out.append(im)
# PDF A4 paisagem (uma vista por página)
pages = []
for im in out:
    W, H = 3508, 2480
    pg = Image.new("RGB", (W, H), (255, 255, 255))
    k = min((W - 200) / im.width, (H - 200) / im.height)
    r = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    pg.paste(r, ((W - r.width) // 2, (H - r.height) // 2))
    pages.append(pg)
pages[0].save("placa_unificadora_montagem.pdf", save_all=True, append_images=pages[1:], resolution=300)
print("ok")
