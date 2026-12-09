"""
Génère toutes les images du QCM dans le dossier 'images/',
puis les COPIE vers les emplacements attendus par ludiscape698d.js :

    images/                      → source unique (ce que vous voulez)
    qcm/1/                       → racine HTML (bannières, .jpg, fond, etc.)
    qcm/1/fx/qcm/                → boutons radio
    qcm/1/fx/time/               → chronomètre

Aucune dépendance externe à part Pillow. Compatible Windows sans Cairo.
"""

import math
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


# ============================================================
# ⚙️  CONFIGURATION
# ============================================================
BASE_DIR = Path(r"C:\Users\mohamed\Desktop\infotc.6te.net\infotc.6te.net\chapitre3\qcm\1")

# 📁 Dossier source où l'on génère TOUTES les images
IMAGES_DIR = BASE_DIR / "images"

# 📁 Emplacements attendus par le HTML
HTML_ROOT   = BASE_DIR                    # bannières, .jpg, fond-white.png…
HTML_FX_QCM = BASE_DIR / "fx" / "qcm"     # ccircle0.png, ccircle1.png
HTML_FX_TIM = BASE_DIR / "fx" / "time"    # timeb0.png … timeb24.png


# ============================================================
# Utilitaires
# ============================================================
def _font(size: int):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf",
                 "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def _ensure_dirs():
    for d in (IMAGES_DIR, HTML_ROOT, HTML_FX_QCM, HTML_FX_TIM):
        d.mkdir(parents=True, exist_ok=True)


def _copy_to(src: Path, dest: Path):
    """Copie src → dest (en écrasant) et log."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    try:
        rel = dest.relative_to(BASE_DIR)
    except ValueError:
        rel = dest
    print(f"  ✓ {src.name:<28} → {rel}")


# ============================================================
# 1) Bannières « Interface Word 2016 »
# ============================================================
def create_word_banner(filename: str, title: str, subtitle: str,
                       ribbon_color=(43, 87, 154)):
    path = IMAGES_DIR / filename
    img = Image.new("RGB", (600, 350), (241, 245, 249))
    draw = ImageDraw.Draw(img)
    f_small, f_med, f_big, f_title = _font(13), _font(16), _font(20), _font(22)

    draw.rectangle([0, 0, 600, 48], fill=(30, 58, 138))
    draw.text((20, 24), "Microsoft Word 2016", fill=(255, 255, 255),
              font=f_med, anchor="lm")

    draw.rectangle([0, 48, 600, 92], fill=(226, 232, 240))
    draw.rectangle([14, 56, 108, 86], fill=ribbon_color)
    draw.text((61, 71), "Accueil", fill=(255, 255, 255), font=f_small, anchor="mm")
    draw.text((155, 71), "Insertion", fill=(51, 65, 85), font=f_small, anchor="mm")
    draw.text((240, 71), "Mise en page", fill=(51, 65, 85), font=f_small, anchor="mm")

    draw.rectangle([0, 92, 600, 198], fill=(255, 255, 255),
                   outline=(203, 213, 225), width=2)
    draw.rounded_rectangle([16, 106, 175, 184], radius=8,
                           fill=(248, 250, 252), outline=(148, 163, 184), width=2)
    draw.text((95, 132), "G   I   S", fill=(30, 41, 59), font=f_big, anchor="mm")
    draw.text((95, 162), "Calibri  12", fill=(71, 85, 105), font=f_small, anchor="mm")

    draw.rounded_rectangle([192, 106, 385, 184], radius=8,
                           fill=(248, 250, 252), outline=(148, 163, 184), width=2)
    for idx, y in enumerate([124, 144, 164]):
        w_line = 140 if idx < 2 else 95
        draw.rounded_rectangle([210, y, 210 + w_line, y + 8],
                               radius=4, fill=(100, 116, 139))

    draw.rounded_rectangle([28, 214, 572, 326], radius=10,
                           fill=(255, 255, 255), outline=(37, 99, 235), width=2)
    draw.text((300, 262), title, fill=(30, 58, 138), font=f_title, anchor="mm")
    draw.text((300, 296), subtitle, fill=(71, 85, 105), font=f_small, anchor="mm")

    img.save(path, format="PNG")


# ============================================================
# 2) Carte arrondie
# ============================================================
def _card(size=(240, 240), bg=(255, 255, 255),
          border=(148, 163, 184), border_w=4, radius=22):
    img = Image.new("RGB", size, bg)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([8, 8, size[0] - 8, size[1] - 8],
                           radius=radius, outline=border, width=border_w)
    return img, draw


# ============================================================
# 3) Icônes Annuler / Rétablir / Enregistrer
# ============================================================
def draw_undo_annuler(path: Path):
    img, draw = _card((240, 240), bg=(239, 246, 255), border=(37, 99, 235))
    draw.arc([56, 52, 196, 172], start=190, end=25, fill=(29, 78, 216), width=14)
    draw.polygon([(44, 118), (84, 88), (80, 146)], fill=(29, 78, 216))
    draw.text((120, 208), "Annuler", fill=(30, 58, 138), font=_font(18), anchor="mm")
    img.save(path, format="PNG")


def draw_redo_retablir(path: Path):
    img, draw = _card((240, 240), bg=(248, 250, 252), border=(148, 163, 184))
    draw.arc([44, 52, 184, 172], start=-10, end=155, fill=(71, 85, 105), width=14)
    draw.polygon([(196, 118), (156, 88), (160, 146)], fill=(71, 85, 105))
    draw.text((120, 208), "Rétablir", fill=(51, 65, 85), font=_font(18), anchor="mm")
    img.save(path, format="PNG")


def draw_save_png(path: Path):
    img, draw = _card((240, 240), bg=(248, 250, 252), border=(148, 163, 184))
    draw.rounded_rectangle([62, 42, 178, 172], radius=12,
                           fill=(59, 130, 246), outline=(29, 78, 216), width=3)
    draw.rectangle([86, 42, 154, 86], fill=(241, 245, 249))
    draw.rounded_rectangle([82, 108, 158, 156], radius=6, fill=(255, 255, 255))
    draw.text((120, 208), "Enregistrer", fill=(51, 65, 85), font=_font(17), anchor="mm")
    img.save(path, format="PNG")


# ============================================================
# 4) Question 10 (.jpg)
# ============================================================
def draw_trame(path: Path):
    img, draw = _card()
    draw.rounded_rectangle([36, 118, 204, 186], radius=8,
                           fill=(254, 240, 138), outline=(202, 138, 4), width=2)
    for y in [136, 154, 172]:
        draw.line([(50, y), (190, y)], fill=(51, 65, 85), width=5)
    draw.polygon([(115, 42), (155, 76), (125, 110), (85, 76)],
                 fill=(59, 130, 246), outline=(29, 78, 216))
    draw.line([(105, 42), (125, 28), (145, 48)], fill=(30, 58, 138), width=4)
    draw.ellipse([152, 82, 168, 106], fill=(234, 179, 8))
    img.save(path, format="JPEG", quality=92)


def draw_enregistrer_jpg(path: Path):
    img, draw = _card()
    draw.rounded_rectangle([46, 46, 194, 194], radius=14,
                           fill=(37, 99, 235), outline=(30, 58, 138), width=4)
    draw.rectangle([76, 46, 164, 96], fill=(241, 245, 249))
    draw.rectangle([132, 56, 150, 86], fill=(37, 99, 235))
    draw.rounded_rectangle([68, 122, 172, 178], radius=8, fill=(255, 255, 255))
    for y in [138, 156]:
        draw.line([(84, y), (156, y)], fill=(148, 163, 184), width=4)
    img.save(path, format="JPEG", quality=92)


def draw_reproduire(path: Path):
    img, draw = _card()
    draw.rounded_rectangle([62, 44, 178, 108], radius=10,
                           fill=(245, 158, 11), outline=(180, 83, 9), width=4)
    draw.rectangle([104, 108, 136, 132],
                   fill=(148, 163, 184), outline=(71, 85, 105), width=3)
    draw.rounded_rectangle([108, 132, 132, 196], radius=8,
                           fill=(59, 130, 246), outline=(29, 78, 216), width=3)
    img.save(path, format="JPEG", quality=92)


def draw_effacer(path: Path):
    img, draw = _card()
    draw.polygon([(56, 152), (138, 62), (186, 106), (104, 196)],
                 fill=(244, 114, 182), outline=(190, 24, 93))
    draw.polygon([(56, 152), (92, 112), (128, 146), (104, 196)],
                 fill=(251, 207, 232), outline=(190, 24, 93))
    draw.line([(44, 196), (196, 196)], fill=(220, 38, 38), width=5)
    img.save(path, format="JPEG", quality=92)


# ============================================================
# 5) Boutons radio
# ============================================================
def create_circle_icon(path: Path, active: bool = False, size: int = 120):
    scale = 4
    canvas = size * scale
    img = Image.new("RGBA", (canvas, canvas), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    pad = 12 * scale
    bbox = [pad, pad, canvas - pad, canvas - pad]
    if not active:
        draw.ellipse(bbox, fill=(255, 255, 255, 235),
                     outline=(148, 163, 184, 255), width=6 * scale)
    else:
        draw.ellipse(bbox, fill=(37, 99, 235, 255),
                     outline=(29, 78, 216, 255), width=6 * scale)
        inner = 36 * scale
        draw.ellipse([inner, inner, canvas - inner, canvas - inner],
                     fill=(255, 255, 255, 255))
    img.resize((size, size), Image.Resampling.LANCZOS).save(path, format="PNG")


# ============================================================
# 6) Cercle tracé main
# ============================================================
def make_hand_circle_frames():
    for step in range(5):
        out = IMAGES_DIR / f"hand-circle{step}.png"
        img = Image.new("RGBA", (800, 450), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        if step > 0:
            end_angle = -90 + step * 90
            draw.arc([160, 55, 640, 395], start=-90, end=end_angle,
                     fill=(220, 38, 38, 255), width=12)
        img.save(out, format="PNG")


# ============================================================
# 7) Fond blanc
# ============================================================
def make_white_bg(path: Path, size=(1280, 720)):
    Image.new("RGB", size, (255, 255, 255)).save(path, format="PNG")


# ============================================================
# 8) Coche verte
# ============================================================
def make_mat_right(path: Path, size=(128, 128)):
    scale = 4
    w, h = size[0] * scale, size[1] * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([10 * scale, 10 * scale, 118 * scale, 118 * scale],
                 fill=(22, 163, 74, 255))
    draw.line(
        [(36 * scale, 66 * scale), (56 * scale, 86 * scale), (94 * scale, 44 * scale)],
        fill=(255, 255, 255, 255), width=10 * scale, joint="curve",
    )
    img.resize(size, Image.Resampling.LANCZOS).save(path, format="PNG")


# ============================================================
# 9) Bilan
# ============================================================
def make_bilan_image(path: Path, size=(240, 240)):
    scale = 4
    w, h = size[0] * scale, size[1] * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [16 * scale, 16 * scale, w - 16 * scale, h - 16 * scale],
        radius=36 * scale,
        fill=(239, 246, 255, 255),
        outline=(37, 99, 235, 255),
        width=6 * scale,
    )
    bars = [
        (56 * scale, 136 * scale, 88 * scale, 176 * scale, (147, 197, 253, 255)),
        (104 * scale, 100 * scale, 136 * scale, 176 * scale, (59, 130, 246, 255)),
        (152 * scale, 64 * scale, 184 * scale, 176 * scale, (29, 78, 216, 255)),
    ]
    for x1, y1, x2, y2, color in bars:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=8 * scale, fill=color)
    img.resize(size, Image.Resampling.LANCZOS).save(path, format="PNG")


# ============================================================
# 10) Chronomètre
# ============================================================
def make_clock_frame(path: Path, frame_index: int,
                     total_frames: int = 25, size: int = 96):
    scale = 4
    w = h = size * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = 10 * scale
    bbox = [pad, pad, w - pad, h - pad]
    draw.ellipse(bbox, fill=(241, 245, 249, 255),
                 outline=(37, 99, 235, 255), width=6 * scale)
    ratio = frame_index / max(1, total_frames - 1)
    start_angle = -90
    end_angle = -90 + int(360 * ratio)
    if end_angle > start_angle:
        fill_color = (239, 68, 68, 190) if ratio >= 0.7 else (37, 99, 235, 180)
        draw.pieslice(bbox, start=start_angle, end=end_angle, fill=fill_color)
    angle_rad = math.radians(end_angle)
    cx, cy = w // 2, h // 2
    radius = (size // 2 - 16) * scale
    hx = cx + int(radius * math.cos(angle_rad))
    hy = cy + int(radius * math.sin(angle_rad))
    draw.line([(cx, cy), (hx, hy)], fill=(30, 41, 59, 255), width=5 * scale)
    draw.ellipse([cx - 6 * scale, cy - 6 * scale,
                  cx + 6 * scale, cy + 6 * scale], fill=(30, 41, 59, 255))
    img.resize((size, size), Image.Resampling.LANCZOS).save(path, format="PNG")


# ============================================================
# 🚀 Génération + copie automatique
# ============================================================
def generate_all():
    print(f"📂 Source : {IMAGES_DIR}")
    print(f"📂 Cible  : {BASE_DIR}\n")
    _ensure_dirs()

    # ------------------------------------------------------------------
    print("[1/7] Bannières Word 2016…")
    banners = [
        ("imgdgrvzo923276.png", "Interface Word 2016",
         "Ruban, onglets et zone de saisie", (37, 99, 235)),
        ("imgzlzebk8703.png", "Mise en forme du texte",
         "Police, taille, gras et italique", (29, 78, 216)),
        ("imgfpqvhv24175.png", "Paragraphe et alignement",
         "Alignement, interligne et espacement", (2, 132, 199)),
        ("imgargneh678332.png", "Mise en page et édition",
         "Disposition, trame et relecture", (14, 116, 144)),
    ]
    for name, title, sub, color in banners:
        create_word_banner(name, title, sub, color)
        _copy_to(IMAGES_DIR / name, HTML_ROOT / name)

    # ------------------------------------------------------------------
    print("\n[2/7] Icônes Annuler / Rétablir / Enregistrer…")
    for fn_name, fn_func in [
        ("imgnzpemc63896.png", draw_redo_retablir),
        ("imgjquvzl666943.png", draw_undo_annuler),
        ("imgufesjs419959.png", draw_save_png),
    ]:
        src = IMAGES_DIR / fn_name
        fn_func(src)
        _copy_to(src, HTML_ROOT / fn_name)

    # ------------------------------------------------------------------
    print("\n[3/7] Question 10 (.jpg)…")
    for fn_name, fn_func in [
        ("trame.jpg", draw_trame),
        ("enregistrer.jpg", draw_enregistrer_jpg),
        ("reproduire.jpg", draw_reproduire),
        ("effacer.jpg", draw_effacer),
    ]:
        src = IMAGES_DIR / fn_name
        fn_func(src)
        _copy_to(src, HTML_ROOT / fn_name)

    # ------------------------------------------------------------------
    print("\n[4/7] Boutons radio fx/qcm/…")
    for fn_name, active in [("ccircle0.png", False), ("ccircle1.png", True)]:
        src = IMAGES_DIR / fn_name
        create_circle_icon(src, active=active)
        _copy_to(src, HTML_FX_QCM / fn_name)

    # ------------------------------------------------------------------
    print("\n[5/7] Cercle animé hand-circle0..4…")
    make_hand_circle_frames()
    for step in range(5):
        fn_name = f"hand-circle{step}.png"
        _copy_to(IMAGES_DIR / fn_name, HTML_ROOT / fn_name)

    # ------------------------------------------------------------------
    print("\n[6/7] Fond + coche verte + bilan…")
    for fn_name, fn_func in [
        ("fond-white.png", make_white_bg),
        ("mat-right.png", make_mat_right),
        ("bilan.png", make_bilan_image),
    ]:
        src = IMAGES_DIR / fn_name
        fn_func(src)
        _copy_to(src, HTML_ROOT / fn_name)

    # ------------------------------------------------------------------
    print("\n[7/7] Chronomètre fx/time/timeb0..24…")
    for idx in range(25):
        src = IMAGES_DIR / f"timeb{idx}.png"
        make_clock_frame(src, frame_index=idx, total_frames=25)
        _copy_to(src, HTML_FX_TIM / f"timeb{idx}.png")

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print(f"✅ Terminé.")
    print(f"   Source  : {IMAGES_DIR}  ({len(list(IMAGES_DIR.iterdir()))} fichiers)")
    print(f"   Racine  : {HTML_ROOT}")
    print(f"   fx/qcm  : {HTML_FX_QCM}")
    print(f"   fx/time : {HTML_FX_TIM}")
    print("=" * 60)


if __name__ == "__main__":
    generate_all()