# -*- coding: utf-8 -*-
"""Desenfoca el fondo del retrato manteniendo el sujeto nitido.

Uso:
    python scripts/blur_background.py

Entrada : assets/perfil.jpg
Salida  : assets/perfil.jpg (sobrescrito) y assets/perfil-original.jpg (respaldo)

El fondo se desenfoca, se oscurece hacia el color de la tarjeta (#020617) con
un degradado radial y se funde con el borde. El sujeto conserva su nitidez.
"""
import tempfile
import urllib.request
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

# visor de sombra sobre los ojos (privacidad)
VISOR_ALPHA = 0.94          # opacidad maxima de la sombra
VISOR_HEIGHT = 96           # alto de la banda, en px
VISOR_BLUR = 9              # suavizado del borde de la banda
VISOR_COLOR = (5, 8, 15)    # casi negro azulado
VISOR_LINE_ALPHA = 0.38     # brillo cian del borde inferior
YUNET_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/"
             "face_detection_yunet/face_detection_yunet_2023mar.onnx")


def _yunet_model() -> Path:
    path = Path(tempfile.gettempdir()) / "jmv-yunet-2023mar.onnx"
    if not path.exists():
        print("descargando detector facial...")
        urllib.request.urlretrieve(YUNET_URL, path)
    return path


def _eye_line(img: Image.Image) -> tuple[float, float, float, float, float] | None:
    """Devuelve (x_izq, y_izq, x_der, y_der, ancho_cara) de la linea de ojos."""
    import cv2

    bgr = cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]
    det = cv2.FaceDetectorYN.create(str(_yunet_model()), "", (w, h), 0.6, 0.3, 5000)
    _, faces = det.detect(bgr)
    if faces is None or len(faces) == 0:
        # respaldo geometrico: ojos al 35 % de la altura, centrados
        y = h * 0.35
        return w * 0.30, y + 8, w * 0.70, y - 8, w * 0.42
    f = max(faces, key=lambda r: r[2] * r[3])
    x, y, fw, fh = (float(v) for v in f[:4])
    pts = f[4:14].reshape(5, 2).astype(float)
    (rx, ry), (lx, ly) = pts[0], pts[1]  # ojo derecho / izquierdo del sujeto
    return rx, ry, lx, ly, fw


def obscure_eyes(img: Image.Image, subject: Image.Image) -> Image.Image:
    """Banda de sombra sobre los ojos: se intuye la cara, no se reconoce."""
    import cv2

    line = _eye_line(img)
    if line is None:
        return img
    ax, ay, bx, by, face_w = line
    cx, cy = (ax + bx) / 2.0, (ay + by) / 2.0
    angle = float(np.degrees(np.arctan2(by - ay, bx - ax)))
    width = face_w * 1.24
    h, w = img.height, img.width

    # mascara de la banda, rotada siguiendo la linea de ojos
    band = np.zeros((h, w), np.uint8)
    rect = ((cx, cy), (width, VISOR_HEIGHT), angle)
    box = cv2.boxPoints(rect).astype(np.int32)
    cv2.fillConvexPoly(band, box, 255)
    alpha = cv2.GaussianBlur(band, (0, 0), VISOR_BLUR).astype(np.float32) / 255.0
    alpha *= np.asarray(subject, np.float32) / 255.0  # no invadir el fondo
    alpha *= VISOR_ALPHA

    # sombra suave mas amplia sobre frente y cuencas
    halo = np.zeros((h, w), np.uint8)
    rect2 = ((cx, cy - 6), (width * 1.06, VISOR_HEIGHT * 1.9), angle)
    cv2.fillConvexPoly(halo, cv2.boxPoints(rect2).astype(np.int32), 255)
    halo = cv2.GaussianBlur(halo, (0, 0), 26).astype(np.float32) / 255.0 * 0.45
    halo *= np.asarray(subject, np.float32) / 255.0

    rgb = np.array(img.convert("RGB")).astype(np.float32)
    dark = np.array(VISOR_COLOR, np.float32)
    out = rgb * (1.0 - halo[..., None]) + dark * halo[..., None]
    out = out * (1.0 - alpha[..., None]) + dark * alpha[..., None]

    # filo cian tenue en la linea de ojos (efecto visor)
    eye = np.zeros((h, w), np.uint8)
    cv2.line(eye, (int(ax), int(ay)), (int(bx), int(by)), 255, 2, cv2.LINE_AA)
    eye = cv2.GaussianBlur(eye, (0, 0), 1.4).astype(np.float32) / 255.0 * VISOR_LINE_ALPHA
    cyan = np.array((34, 211, 238), np.float32)
    out = out * (1.0 - eye[..., None]) + cyan * eye[..., None]

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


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

    # privacidad: visor de sombra sobre los ojos
    result = obscure_eyes(result, mask)

    result.save(SRC, "JPEG", quality=93, optimize=True, progressive=True)
    print(f"OK · metodo={method} · {w}x{h} · {SRC.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
