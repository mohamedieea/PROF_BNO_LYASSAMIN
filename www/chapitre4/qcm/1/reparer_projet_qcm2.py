import argparse
import os
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(r"C:\Users\mohamed\Documents\GitHub\PROF_BNO_LYASSAMIN")
MODULE_DIR = REPO_ROOT / r"www\chapitre4\qcm\1"
IMG_DIR = MODULE_DIR / "images"


def load_font(size: int, bold: bool = False):
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def draw_excel_ui(
    w: int,
    h: int,
    name_box: str = "A1",
    formula_text: str = "",
    cols: int = 5,
    rows: int = 6,
    active_cell: tuple | None = None,
    ranges: list | None = None,
    cell_texts: dict | None = None,
    show_tabs: bool = False,
    highlight_tabs: bool = False,
) -> Image.Image:
    """Dessine une capture réaliste de feuille Microsoft Excel 2016."""
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    f_ui = load_font(13, bold=False)
    f_bold = load_font(13, bold=True)
    f_hdr = load_font(12, bold=True)

    # 1. Bandeau supérieur vert Excel + barre de formule
    top_bar_h = 26
    formula_bar_h = 28
    draw.rectangle([0, 0, w, top_bar_h], fill=(33, 115, 70, 255))
    draw.text((10, 5), "Classeur1 - Microsoft Excel", fill=(255, 255, 255, 255), font=f_bold)

    y_fb = top_bar_h
    draw.rectangle([0, y_fb, w, y_fb + formula_bar_h], fill=(243, 244, 246, 255), outline=(209, 213, 219, 255))
    # Zone Nom
    draw.rectangle([6, y_fb + 4, 78, y_fb + formula_bar_h - 4], fill=(255, 255, 255, 255), outline=(156, 163, 175, 255))
    draw.text((26, y_fb + 6), name_box, fill=(17, 24, 39, 255), font=f_bold)
    # Bouton fx + barre de formule
    draw.text((88, y_fb + 6), "fx", fill=(107, 114, 128, 255), font=f_bold)
    draw.rectangle([112, y_fb + 4, w - 8, y_fb + formula_bar_h - 4], fill=(255, 255, 255, 255), outline=(209, 213, 219, 255))
    if formula_text:
        draw.text((120, y_fb + 6), formula_text, fill=(17, 24, 39, 255), font=f_ui)

    # 2. Grille Excel
    grid_y = y_fb + formula_bar_h
    tabs_h = 28 if show_tabs else 0
    grid_h = h - grid_y - tabs_h
    row_hdr_w = 40
    col_hdr_h = 24
    col_w = (w - row_hdr_w) // cols
    row_h = (grid_h - col_hdr_h) // rows

    # Fond en-têtes
    draw.rectangle([0, grid_y, w, grid_y + col_hdr_h], fill=(230, 232, 236, 255))
    draw.rectangle([0, grid_y, row_hdr_w, grid_y + grid_h], fill=(230, 232, 236, 255))
    draw.rectangle([0, grid_y, row_hdr_w, grid_y + col_hdr_h], outline=(191, 195, 201, 255))

    # Colonnes A, B, C...
    for c in range(cols):
        x0 = row_hdr_w + c * col_w
        x1 = w if c == cols - 1 else x0 + col_w
        is_sel_col = (active_cell and active_cell[0] == c) or any(r[0] <= c <= r[2] for r in (ranges or []))
        bg_c = (210, 232, 218, 255) if is_sel_col else (230, 232, 236, 255)
        fg_c = (33, 115, 70, 255) if is_sel_col else (55, 65, 81, 255)
        draw.rectangle([x0, grid_y, x1, grid_y + col_hdr_h], fill=bg_c, outline=(191, 195, 201, 255))
        draw.text((x0 + (x1 - x0) // 2 - 4, grid_y + 4), chr(ord("A") + c), fill=fg_c, font=f_hdr)

    # Lignes 1..N
    for r in range(rows):
        y0 = grid_y + col_hdr_h + r * row_h
        y1 = grid_y + grid_h if r == rows - 1 else y0 + row_h
        is_sel_row = (active_cell and active_cell[1] == r) or any(rg[1] <= r <= rg[3] for rg in (ranges or []))
        bg_r = (210, 232, 218, 255) if is_sel_row else (230, 232, 236, 255)
        fg_r = (33, 115, 70, 255) if is_sel_row else (55, 65, 81, 255)
        draw.rectangle([0, y0, row_hdr_w, y1], fill=bg_r, outline=(191, 195, 201, 255))
        draw.text((15, y0 + (y1 - y0) // 2 - 7), str(r + 1), fill=fg_r, font=f_hdr)

        for c in range(cols):
            x0 = row_hdr_w + c * col_w
            x1 = w if c == cols - 1 else x0 + col_w
            draw.rectangle([x0, y0, x1, y1], fill=(255, 255, 255, 255), outline=(212, 216, 221, 255))

    # 3. Plages sélectionnées
    for idx, (c1, r1, c2, r2) in enumerate(ranges or []):
        x0 = row_hdr_w + c1 * col_w
        y0 = grid_y + col_hdr_h + r1 * row_h
        x1 = w if c2 == cols - 1 else row_hdr_w + (c2 + 1) * col_w
        y1 = grid_y + grid_h if r2 == rows - 1 else grid_y + col_hdr_h + (r2 + 1) * row_h
        draw.rectangle([x0, y0, x1, y1], fill=(217, 234, 211, 255), outline=(33, 115, 70, 255), width=3)
        # Première cellule de la plage reste blanche comme dans Excel
        fx1 = w if c1 == cols - 1 else row_hdr_w + (c1 + 1) * col_w
        fy1 = grid_y + grid_h if r1 == rows - 1 else grid_y + col_hdr_h + (r1 + 1) * row_h
        draw.rectangle([x0 + 2, y0 + 2, fx1 - 2, fy1 - 2], fill=(255, 255, 255, 255))
        draw.rectangle([x1 - 6, y1 - 6, x1 + 2, y1 + 2], fill=(33, 115, 70, 255))

    # 4. Cellule active
    if active_cell:
        c, r = active_cell
        x0 = row_hdr_w + c * col_w
        y0 = grid_y + col_hdr_h + r * row_h
        x1 = w if c == cols - 1 else x0 + col_w
        y1 = grid_y + grid_h if r == rows - 1 else y0 + row_h
        draw.rectangle([x0, y0, x1, y1], fill=(255, 255, 255, 255), outline=(33, 115, 70, 255), width=3)
        draw.rectangle([x1 - 6, y1 - 6, x1 + 2, y1 + 2], fill=(33, 115, 70, 255))

    # 5. Textes éventuels dans les cellules
    for (c, r), txt in (cell_texts or {}).items():
        x0 = row_hdr_w + c * col_w
        y0 = grid_y + col_hdr_h + r * row_h
        draw.text((x0 + 8, y0 + 5), txt, fill=(17, 24, 39, 255), font=f_ui)

    # 6. Barre d'onglets en bas
    if show_tabs:
        ty = h - tabs_h
        draw.rectangle([0, ty, w, h], fill=(238, 240, 243, 255), outline=(191, 195, 201, 255))
        tx = 46
        for idx, label in enumerate(("Feuil1", "Feuil2", "Feuil3")):
            tw = 72
            is_act = idx == 0
            fill = (255, 255, 255, 255) if is_act else (225, 228, 232, 255)
            col = (33, 115, 70, 255) if is_act else (75, 85, 99, 255)
            draw.rectangle([tx, ty + 3, tx + tw, h - 2], fill=fill, outline=(180, 185, 192, 255))
            if is_act:
                draw.line([(tx, h - 3), (tx + tw, h - 3)], fill=(33, 115, 70, 255), width=3)
            draw.text((tx + 14, ty + 6), label, fill=col, font=f_bold if is_act else f_ui)
            tx += tw + 4
        draw.ellipse([tx + 6, ty + 6, tx + 22, ty + 22], outline=(107, 114, 128, 255), width=1)
        draw.text((tx + 11, ty + 5), "+", fill=(75, 85, 99, 255), font=f_bold)
        if highlight_tabs:
            draw.rectangle([42, ty + 1, tx + 28, h - 1], outline=(220, 38, 38, 255), width=3)

    return img


def generate_all():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    f_xl = load_font(22, bold=True)
    f_md = load_font(15, bold=True)
    f_sm = load_font(13, bold=False)

    # 1. logo.png (Accueil : logo Excel 2016)
    logo = Image.new("RGBA", (220, 110), (255, 255, 255, 0))
    d = ImageDraw.Draw(logo)
    d.rounded_rectangle([8, 8, 212, 102], radius=14, fill=(33, 115, 70, 255))
    d.rectangle([24, 26, 74, 84], fill=(24, 90, 55, 255), outline=(255, 255, 255, 255), width=2)
    d.text((40, 41), "X", fill=(255, 255, 255, 255), font=f_xl)
    d.text((88, 30), "Excel 2016", fill=(255, 255, 255, 255), font=f_md)
    d.text((88, 56), "Microsoft Office", fill=(209, 250, 229, 255), font=f_sm)
    logo.save(IMG_DIR / "logo.png", "PNG")

    # 2. imgukzhva241300.png (Accueil gauche : icône classeur Excel)
    icon_xl = Image.new("RGBA", (160, 160), (255, 255, 255, 0))
    d = ImageDraw.Draw(icon_xl)
    d.rounded_rectangle([14, 14, 146, 146], radius=22, fill=(33, 115, 70, 255))
    d.rectangle([44, 44, 116, 116], outline=(255, 255, 255, 255), width=3)
    d.text((71, 65), "X", fill=(255, 255, 255, 255), font=f_xl)
    icon_xl.save(IMG_DIR / "imgukzhva241300.png", "PNG")

    # 3. imgaaidea717585.png & imgoqvijo138847.png (Accueil : aperçus feuille Excel)
    draw_excel_ui(420, 254, name_box="B3", formula_text="=SOMME(B1:B2)", cols=5, rows=6, active_cell=(1, 2), cell_texts={(1, 0): "120", (1, 1): "85", (1, 2): "205"}, show_tabs=True).save(IMG_DIR / "imgaaidea717585.png", "PNG")
    draw_excel_ui(240, 130, name_box="A1", formula_text="Tableau", cols=4, rows=4, active_cell=(0, 0), show_tabs=True).save(IMG_DIR / "imgoqvijo138847.png", "PNG")

    # 4. imgpqmzgd298247.png (Q3: Cellule / Q4: adresse B4 / Q5: bordure cellule active + saisie)
    draw_excel_ui(440, 190, name_box="B4", formula_text="Note", cols=5, rows=5, active_cell=(1, 3), cell_texts={(1, 3): "Note"}).save(IMG_DIR / "imgpqmzgd298247.png", "PNG")

    # 5. imgrqslhl249587.png (Q6: adresse cellule active = C3)
    draw_excel_ui(440, 190, name_box="C3", formula_text="", cols=5, rows=5, active_cell=(2, 2)).save(IMG_DIR / "imgrqslhl249587.png", "PNG")

    # 6. 20230407012126.png (Q6 & Q10: encadré astuce saisie)
    tip = Image.new("RGBA", (180, 110), (255, 255, 255, 0))
    d = ImageDraw.Draw(tip)
    d.rounded_rectangle([8, 10, 172, 98], radius=10, fill=(254, 249, 195, 255), outline=(202, 138, 4, 255), width=2)
    d.text((22, 26), "Exemple valide :", fill=(133, 77, 14, 255), font=f_md)
    d.text((48, 56), "B4  ou  C3", fill=(17, 24, 39, 255), font=f_md)
    tip.save(IMG_DIR / "20230407012126.png", "PNG")

    # 7. imgcozlom589279.png (Q7: nom visible dans un onglet)
    draw_excel_ui(460, 286, name_box="A1", cols=5, rows=6, active_cell=(0, 0), show_tabs=True, highlight_tabs=True).save(IMG_DIR / "imgcozlom589279.png", "PNG")

    # 8. imgakfbin857829.png (Q8: Plage de cellules / Q9: référence B2:C5)
    draw_excel_ui(420, 185, name_box="B2", cols=5, rows=6, ranges=[(1, 1, 2, 4)]).save(IMG_DIR / "imgakfbin857829.png", "PNG")

    # 9. imgzdajit532846.png (Q10: la feuille contient 3 plages de cellules)
    draw_excel_ui(
        420,
        195,
        name_box="A1",
        cols=6,
        rows=6,
        ranges=[(0, 0, 1, 1), (3, 1, 4, 2), (1, 4, 4, 5)],
    ).save(IMG_DIR / "imgzdajit532846.png", "PNG")

    # 10. 20230410001325.png (Q12: onglets de feuille au bas de chaque classeur)
    draw_excel_ui(420, 175, name_box="A1", cols=5, rows=3, active_cell=(0, 0), show_tabs=True, highlight_tabs=True).save(IMG_DIR / "20230410001325.png", "PNG")

    # Reconstruire 1_corrige.zip
    zip_base = MODULE_DIR.parent / "1_corrige"
    tmp_pack = MODULE_DIR.parent / "_tmp_pack_1"
    if tmp_pack.exists():
        shutil.rmtree(tmp_pack)
    shutil.copytree(
        MODULE_DIR,
        tmp_pack / "1",
        ignore=shutil.ignore_patterns("_backup_avant_fix", "*.json", "*.py"),
    )
    zip_path = shutil.make_archive(str(zip_base), "zip", root_dir=tmp_pack)
    shutil.rmtree(tmp_pack)
    print("OK - Images Excel générées et archive mise à jour :", zip_path)


if __name__ == "__main__":
    generate_all()