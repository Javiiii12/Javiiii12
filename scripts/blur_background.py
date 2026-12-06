# -*- coding: utf-8 -*-
"""Desenfoca el fondo del retrato manteniendo el sujeto nitido.

Uso:
    python scripts/blur_background.py

Entrada : assets/perfil.jpg
Salida  : assets/perfil.jpg (sobrescrito) y assets/perfil-original.jpg (respaldo)

El fondo se desenfoca, se oscurece hacia el color de la tarjeta (#020617) con
un degradado radial y se funde con el borde. El sujeto conserva su nitidez.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SRC = ASSETS / "perfil.jpg"
BACKUP = ASSETS / "perfil-original.jpg"

CARD_BG = (2, 6, 23)        # #020617, mismo fondo que la portada
BLUR_RADIUS = 22            # px de desenfoque del fondo
BACKGROUND_DARKEN = 0.8     # brillo del fondo antes del degradado
EDGE_FEATHER = 2            # suavizado extra del borde de la mascara
VIGNETTE_INNER = 0.18       # radio (relativo) donde empieza a oscurecerse
VIGNETTE_OUTER = 0.62       # radio (relativo) donde ya es color de tarjeta


def rembg_mask(img: Image.Image) -> Image.Image | None:
    try:
        from rembg import remove, new_session
    except Exception:
        return None
    try:
        out = remove(img, session=new_session("u2net"))
    except Exception as exc:  # modelo no descargable, etc.
        print(f"rembg fallo ({exc}); usando GrabCut")
        return None
    if out.mode != "RGBA":
        out = out.convert("RGBA")
    return out.getchannel("A")


def grabcut_mask(img: Image.Image) -> Image.Image:
    import cv2

    rgb = np.array(img.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]

    # rectangulo inicial: el sujeto suele ocupar el centro
    m = int(min(h, w) * 0.06)
    rect = (m, m, w - 2 * m, h - 2 * m)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    mask = np.zeros((h, w), np.uint8)
    cv2.grabCut(bgr, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg = cv2.medianBlur(fg, 7)
    fg = cv2.GaussianBlur(fg, (0, 0), 3)
    return Image.fromarray(fg, "L")


def vignette(size: tuple[int, int], inner: float, outer: float) -> Image.Image:
    """Mascara radial: 255 en el centro, 0 en los bordes."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2.0, h * 0.42
    r = np.sqrt(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2)
    a = (r - inner) / max(1e-6, (outer - inner))
    a = np.clip(a, 0.0, 1.0)
    # suavizado tipo smoothstep para que no se vea el corte
    a = a * a * (3.0 - 2.0 * a)
    return Image.fromarray(((1.0 - a) * 255).astype(np.uint8), "L")


def main() -> None:
    if not BACKUP.exists():
        BACKUP.write_bytes(SRC.read_bytes())
        print(f"respaldo creado: {BACKUP.name}")

    # idempotente: siempre parte del original, nunca de una version ya tratada
    img = Image.open(BACKUP).convert("RGB")
    w, h = img.size

    mask = rembg_mask(img)
    if mask is None:
        mask = grabcut_mask(img)
        method = "grabcut"
    else:
        method = "rembg"

    if EDGE_FEATHER:
        mask = mask.filter(ImageFilter.GaussianBlur(EDGE_FEATHER))

    # fondo: desenfocado + oscurecido + fundido radial hacia el color de tarjeta
    background = img.filter(ImageFilter.GaussianBlur(BLUR_RADIUS))
    background = ImageEnhance.Brightness(background).enhance(BACKGROUND_DARKEN)
    background = Image.composite(background, Image.new("RGB", img.size, CARD_BG),
                                 vignette(img.size, VIGNETTE_INNER, VIGNETTE_OUTER))

    # composicion: sujeto nitido sobre fondo desenfocado (mascara suavizada)
    result = Image.composite(img, background, mask)

    result.save(SRC, "JPEG", quality=93, optimize=True, progressive=True)
    print(f"OK · metodo={method} · {w}x{h} · {SRC.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
