import os
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent


def trouver_dossier_projet():
    for candidat in [BASE_DIR, BASE_DIR / "js", BASE_DIR / "javascript"]:
        if (candidat / "pagee26d.js").exists():
            return candidat.parent if candidat.name in ("js", "javascript") else candidat
    for f in BASE_DIR.rglob("pagee26d.js"):
        return f.parent.parent if f.parent.name in ("js", "javascript") else f.parent
    return BASE_DIR


PROJECT_DIR = trouver_dossier_projet()
IMAGES_DIR = PROJECT_DIR / "images"


def get_font(size=18):
    for name in ["arial.ttf", "DejaVuSans.ttf", "segoeui.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


def save_img(img: Image.Image, filename: str):
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    path = IMAGES_DIR / filename
    if path.suffix.lower() in (".jpg", ".jpeg") and img.mode != "RGB":
        img = img.convert("RGB")
    img.save(path, quality=95)
    print(f"[OK] {path}")


def draw_grid(draw, x, y, rows, cols, cell_w, cell_h, outline="#2F5597", fill="#FFFFFF", width=2, merged_top=False):
    for r in range(rows):
        for c in range(cols):
            if merged_top and r == 0 and c > 0:
                continue
            x0 = x + c * cell_w
            y0 = y + r * cell_h
            x1 = x + (cols * cell_w if (merged_top and r == 0) else (c + 1) * cell_w)
            y1 = y0 + cell_h
            draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)


def generer_toutes_les_images():
    f_title = get_font(20)
    f_med = get_font(16)
    f_small = get_font(13)

    # 1. Fond blanc
    save_img(Image.new("RGB", (960, 720), "#FFFFFF"), "fond-white.png")

    # 2. Question 01/10 : Tableau 3 lignes x 5 colonnes (compatible avec 3 et 5 dans poff[1])
    img1 = Image.new("RGB", (440, 170), "#F8FAFC")
    d1 = ImageDraw.Draw(img1)
    d1.rectangle([4, 4, 435, 165], outline="#B4C6E7", width=2)
    draw_grid(d1, 20, 20, rows=3, cols=5, cell_w=80, cell_h=42, outline="#1F4E79", fill="#FFFFFF", width=2)
    save_img(img1, "20230218085838.jpg")

    # 3. Question 02/10 : Ruban Disposition -> Fusionner
    img2 = Image.new("RGB", (500, 160), "#F3F2F1")
    d2 = ImageDraw.Draw(img2)
    d2.rectangle([5, 5, 494, 154], outline="#8A8886", width=2)
    d2.rectangle([15, 12, 130, 42], fill="#FFFFFF", outline="#2B579A", width=2)
    d2.text((25, 19), "Création", fill="#323130", font=f_med)
    d2.rectangle([135, 12, 270, 42], fill="#2B579A", outline="#2B579A", width=2)
    d2.text((155, 19), "Disposition", fill="#FFFFFF", font=f_med)
    d2.rectangle([25, 55, 220, 140], fill="#E1DFDD", outline="#2B579A", width=2)
    draw_grid(d2, 40, 68, rows=2, cols=2, cell_w=24, cell_h=18, outline="#2B579A", merged_top=True)
    d2.text((100, 75), "Fusionner", fill="#2B579A", font=f_title)
    save_img(img2, "imgpqprkg917740.png")

    # 4. Question 03/10 : Deux tableaux (différences : Bordures, Largeur colonnes, Fusionnement)
    img3 = Image.new("RGB", (710, 160), "#FFFFFF")
    d3 = ImageDraw.Draw(img3)
    d3.text((95, 8), "Tableau 1", fill="#1F4E79", font=f_med)
    draw_grid(d3, 25, 35, rows=3, cols=3, cell_w=85, cell_h=34, outline="#000000", width=1)
    d3.text((465, 8), "Tableau 2", fill="#1F4E79", font=f_med)
    # Tableau 2 : bordures épaisses colorées, colonnes de largeurs différentes, ligne du haut fusionnée
    d3.rectangle([365, 35, 685, 69], fill="#D9E1F2", outline="#C00000", width=3)
    widths = [60, 140, 120]
    for r in [1, 2]:
        cx = 365
        for w in widths:
            d3.rectangle([cx, 35 + r * 34, cx + w, 35 + (r + 1) * 34], fill="#FFFFFF", outline="#C00000", width=3)
            cx += w
    save_img(img3, "20230218154232.jpg")

    # 5. Question 04/10 & 06/10 : Icône Orienter le texte
    img4 = Image.new("RGB", (170, 130), "#FFFFFF")
    d4 = ImageDraw.Draw(img4)
    d4.rectangle([8, 8, 161, 121], fill="#F3F2F1", outline="#2B579A", width=2)
    d4.text((48, 28), "A", fill="#2B579A", font=get_font(42))
    d4.line([(115, 25), (115, 95)], fill="#C00000", width=4)
    d4.polygon([(115, 102), (107, 88), (123, 88)], fill="#C00000")
    d4.text((22, 95), "Orientation", fill="#323130", font=f_small)
    save_img(img4, "orientere.jpg")

    # 6. Question 05/10 : Icône Bordures
    img5 = Image.new("RGB", (196, 169), "#FFFFFF")
    d5 = ImageDraw.Draw(img5)
    d5.rectangle([10, 10, 185, 158], fill="#F3F2F1", outline="#8A8886", width=2)
    draw_grid(d5, 48, 28, rows=2, cols=2, cell_w=50, cell_h=45, outline="#A6A6A6", width=2)
    d5.rectangle([48, 28, 148, 118], outline="#C00000", width=4)
    d5.text((58, 130), "Bordures", fill="#323130", font=f_med)
    save_img(img5, "imgvbbjlm185290.png")

    # 7. Question 06/10 : Icônes Aligner et Fusionner
    img_al = Image.new("RGB", (130, 115), "#FFFFFF")
    dal = ImageDraw.Draw(img_al)
    dal.rectangle([6, 6, 123, 108], fill="#F3F2F1", outline="#2B579A", width=2)
    for idx, y in enumerate([25, 45, 65]):
        dal.line([(25, y), (105 if idx != 1 else 75, y)], fill="#2B579A", width=4)
    dal.text((34, 82), "Aligner", fill="#323130", font=f_small)
    save_img(img_al, "aligner.jpg")

    img_fu = Image.new("RGB", (130, 115), "#FFFFFF")
    dfu = ImageDraw.Draw(img_fu)
    dfu.rectangle([6, 6, 123, 108], fill="#F3F2F1", outline="#2B579A", width=2)
    draw_grid(dfu, 22, 20, rows=2, cols=2, cell_w=42, cell_h=26, outline="#2B579A", fill="#D9E1F2", merged_top=True)
    dfu.text((28, 82), "Fusionner", fill="#323130", font=f_small)
    save_img(img_fu, "fusionner.jpg")

    # 8. Question 09/10 : Fusionner des cellules adjacentes
    img9 = Image.new("RGB", (260, 150), "#FFFFFF")
    d9 = ImageDraw.Draw(img9)
    draw_grid(d9, 20, 20, rows=2, cols=3, cell_w=72, cell_h=50, outline="#1F4E79", fill="#E9EDF4", merged_top=True)
    d9.text((55, 35), "Cellules combinées", fill="#1F4E79", font=f_small)
    save_img(img9, "fus.jpg")

    # 9. Question 10/10 : Hauteur de la ligne & Largeur de la colonne
    img10_h = Image.new("RGB", (222, 56), "#F3F2F1")
    d10h = ImageDraw.Draw(img10_h)
    d10h.rectangle([2, 2, 219, 53], outline="#2B579A", width=2)
    d10h.text((12, 17), "Hauteur :  [ 0,8 cm  ]", fill="#000000", font=f_med)
    save_img(img10_h, "imgnzcfvb288352.png")

    img10_w = Image.new("RGB", (222, 56), "#F3F2F1")
    d10w = ImageDraw.Draw(img10_w)
    d10w.rectangle([2, 2, 219, 53], outline="#2B579A", width=2)
    d10w.text((12, 17), "Largeur :  [ 3,5 cm  ]", fill="#000000", font=f_med)
    save_img(img10_w, "imglswgnh938759.png")

    # 10. Bouton Suivant (mat-right.png) & icônes secondaires
    btn = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    db = ImageDraw.Draw(btn)
    db.ellipse([2, 2, 53, 53], fill="#0097A9")
    db.polygon([(22, 16), (38, 28), (22, 40)], fill="#FFFFFF")
    save_img(btn, "mat-right.png")

    warn = Image.new("RGBA", (37, 36), (0, 0, 0, 0))
    dw = ImageDraw.Draw(warn)
    dw.polygon([(18, 2), (35, 34), (2, 34)], fill="#FFC000", outline="#C00000")
    dw.text((16, 12), "!", fill="#000000", font=f_med)
    save_img(warn, "imglvvjkb849780.png")

    bilan = Image.new("RGB", (100, 100), "#E9EDF4")
    ImageDraw.Draw(bilan).text((22, 40), "BILAN", fill="#1F4E79", font=f_med)
    save_img(bilan, "bilan.png")

    for deco in ["imgdgrvzo923276.png", "imgzlzebk8703.png", "imgfpqvhv24175.png", "imgargneh678332.png"]:
        im = Image.new("RGB", (200, 150), "#FFFFFF")
        di = ImageDraw.Draw(im)
        draw_grid(di, 20, 20, rows=3, cols=3, cell_w=52, cell_h=35, outline="#4472C4")
        save_img(im, deco)


if __name__ == "__main__":
    print(f"Dossier projet détecté : {PROJECT_DIR}")
    generer_toutes_les_images()
    print("Terminé : toutes les images compatibles ont été créées dans images/.")