import argparse
import html
import json
import math
import os
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DEFAULT_REPO_ROOT = r"C:\Users\mohamed\Documents\GitHub\PROF_BNO_LYASSAMIN"
DEFAULT_QCM_DIR = r"www\chapitre4\qcm"
VALID_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


# ==============================================================================
# 1. POLICES & UTILITAIRES SÛRS
# ==============================================================================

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


def safe_text(draw: ImageDraw.ImageDraw, xy: tuple, text: str, fill: tuple, font=None):
    clean = (
        (text or "")
        .replace("é", "e").replace("è", "e").replace("ê", "e").replace("ë", "e")
        .replace("à", "a").replace("â", "a").replace("ù", "u").replace("û", "u")
        .replace("ô", "o").replace("î", "i").replace("ï", "i").replace("ç", "c")
        .replace("É", "E").replace("È", "E").replace("À", "A").replace("Ç", "C")
        .replace("—", "-").replace("–", "-").replace("’", "'")
    )
    ascii_txt = clean.encode("ascii", "replace").decode("ascii")
    if font is not None:
        draw.text(xy, ascii_txt, fill=fill, font=font)
    else:
        draw.text(xy, ascii_txt, fill=fill)


def clamp_rect(x0, y0, x1, y1, max_w, max_h):
    x0 = max(0, min(int(x0), max_w))
    y0 = max(0, min(int(y0), max_h))
    x1 = max(x0, min(int(x1), max_w))
    y1 = max(y0, min(int(y1), max_h))
    return [x0, y0, x1, y1]


def normalize_key(text: str) -> str:
    t = (text or "").lower().strip()
    t = (
        t.replace("é", "e").replace("è", "e").replace("ê", "e")
        .replace("à", "a").replace("ç", "c")
    )
    return re.sub(r"[^a-z0-9]+", "", t)


def strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def cell_ref_to_coords(cell_ref: str):
    m = re.match(r"^\$?([A-Za-z])\$?(\d+)$", cell_ref.strip())
    if not m:
        return None
    col = ord(m.group(1).upper()) - ord("A")
    row = int(m.group(2)) - 1
    if 0 <= col < 10 and 0 <= row < 15:
        return (col, row)
    return None


def range_ref_to_coords(range_ref: str):
    parts = range_ref.split(":")
    if len(parts) != 2:
        return None
    c1 = cell_ref_to_coords(parts[0])
    c2 = cell_ref_to_coords(parts[1])
    if c1 and c2:
        return (min(c1[0], c2[0]), min(c1[1], c2[1]), max(c1[0], c2[0]), max(c1[1], c2[1]))
    return None


# ==============================================================================
# 2. RENDUS SPÉCIALISÉS (OUTILS EXCEL, ASSOCIATION, GRILLES, GRAPHIQUES)
# ==============================================================================

def draw_tool_card(w: int, h: int, tool: str) -> Image.Image:
    """Dessine une vignette distincte pour les questions d'association Excel."""
    w, h = max(110, int(w)), max(80, int(h))
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    f_lbl = load_font(max(11, min(14, h // 7)), bold=True)

    d.rounded_rectangle([2, 2, w - 3, h - 3], radius=8, fill=(248, 250, 252, 255), outline=(148, 163, 184, 255), width=2)

    if tool == "fusionner":
        # 3 cellules fusionnées en une seule avec flèches latérales
        pad_x = max(12, w // 7)
        y0, y1 = max(16, h // 4), min(h - 28, (h * 3) // 5)
        d.rectangle([pad_x, y0, w - pad_x, y1], fill=(219, 234, 254, 255), outline=(33, 115, 70, 255), width=3)
        mid_y = (y0 + y1) // 2
        d.line([(pad_x + 8, mid_y), (w // 2 - 14, mid_y)], fill=(30, 64, 175, 255), width=2)
        d.line([(w // 2 + 14, mid_y), (w - pad_x - 8, mid_y)], fill=(30, 64, 175, 255), width=2)
        safe_text(d, (w // 2 - 10, mid_y - 8), "AB", (30, 64, 175, 255), f_lbl)
        safe_text(d, (12, h - 22), "Fusionner", (15, 23, 42, 255), f_lbl)

    elif tool == "remplissage":
        # Pot de peinture + bande de couleur de remplissage
        px, py = w // 2 - 18, max(12, h // 6)
        d.polygon([(px + 18, py), (px + 38, py + 18), (px + 20, py + 36), (px, py + 18)], fill=(100, 116, 139, 255), outline=(30, 41, 59, 255))
        d.ellipse([px + 34, py + 24, px + 46, py + 42], fill=(250, 204, 21, 255))
        by0, by1 = h - 46, h - 26
        colors = [(254, 240, 138, 255), (187, 247, 208, 255), (191, 219, 254, 255), (254, 202, 202, 255)]
        bw = max(16, (w - 28) // len(colors))
        for i, col in enumerate(colors):
            x0 = 14 + i * bw
            d.rectangle([x0, by0, x0 + bw - 2, by1], fill=col, outline=(71, 85, 105, 255))
        safe_text(d, (12, h - 21), "Remplissage", (15, 23, 42, 255), f_lbl)

    elif tool == "bordure":
        # Grille avec cadre extérieur épais et traits intérieurs
        pad_x = max(18, w // 5)
        y0, y1 = max(12, h // 6), h - 30
        d.rectangle([pad_x, y0, w - pad_x, y1], fill=(255, 255, 255, 255), outline=(15, 23, 42, 255), width=4)
        mx = (pad_x + w - pad_x) // 2
        my = (y0 + y1) // 2
        d.line([(mx, y0), (mx, y1)], fill=(148, 163, 184, 255), width=1)
        d.line([(pad_x, my), (w - pad_x, my)], fill=(148, 163, 184, 255), width=1)
        safe_text(d, (12, h - 21), "Bordure", (15, 23, 42, 255), f_lbl)

    elif tool == "alignement":
        # Barres horizontales représentant gauche, centre, droite
        y_base = max(16, h // 5)
        widths = [w - 36, (w - 36) // 2, (w - 36) * 3 // 4]
        for i, bw in enumerate(widths):
            yy = y_base + i * 12
            if yy + 6 > h - 26:
                break
            if i == 0:
                x0, x1 = 18, 18 + bw
            elif i == 1:
                x0, x1 = (w - bw) // 2, (w + bw) // 2
            else:
                x0, x1 = w - 18 - bw, w - 18
            d.rectangle([x0, yy, x1, yy + 6], fill=(33, 115, 70, 255))
        safe_text(d, (12, h - 21), "Alignement", (15, 23, 42, 255), f_lbl)

    else:
        return draw_excel_grid(w=w, h=h, name_box="A1", active_cell=(1, 1))

    return img


def draw_excel_grid(
    w: int = 440,
    h: int = 210,
    name_box: str = "A1",
    formula_text: str = "",
    cols: int = 5,
    rows: int = 6,
    active_cell=None,
    ranges=None,
    cell_texts=None,
    cell_styles=None,
    show_tabs: bool = False,
    highlight_tabs: bool = False,
    chart_type: str | None = None,
    show_filter_arrows: bool = False,
) -> Image.Image:
    w, h = max(220, int(w)), max(140, int(h))
    cols, rows = max(2, int(cols)), max(2, int(rows))

    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)

    f_ui = load_font(12, bold=False)
    f_bold = load_font(12, bold=True)
    f_hdr = load_font(11, bold=True)

    top_bar_h = min(24, h // 6)
    d.rectangle(clamp_rect(0, 0, w, top_bar_h, w, h), fill=(33, 115, 70, 255))
    safe_text(d, (10, 4), "Classeur1 - Microsoft Excel", (255, 255, 255, 255), f_bold)

    y_fb = top_bar_h
    fb_h = min(26, max(18, (h - top_bar_h) // 6))
    d.rectangle(clamp_rect(0, y_fb, w, y_fb + fb_h, w, h), fill=(243, 244, 246, 255), outline=(209, 213, 219, 255))
    d.rectangle(clamp_rect(6, y_fb + 3, 76, y_fb + fb_h - 3, w, h), fill=(255, 255, 255, 255), outline=(156, 163, 175, 255))
    safe_text(d, (20, y_fb + 5), name_box, (17, 24, 39, 255), f_bold)
    safe_text(d, (84, y_fb + 5), "fx", (107, 114, 128, 255), f_bold)
    d.rectangle(clamp_rect(106, y_fb + 3, w - 6, y_fb + fb_h - 3, w, h), fill=(255, 255, 255, 255), outline=(209, 213, 219, 255))
    if formula_text:
        safe_text(d, (112, y_fb + 5), formula_text[:52], (17, 24, 39, 255), f_ui)

    grid_y = y_fb + fb_h
    tabs_h = min(26, max(18, h // 8)) if show_tabs else 0
    grid_bottom = max(grid_y + 30, h - tabs_h)
    grid_h = grid_bottom - grid_y

    row_hdr_w = min(38, max(24, w // 9))
    col_hdr_h = min(22, max(14, grid_h // 6))
    col_w = max(14, (w - row_hdr_w) // cols)
    row_h = max(10, (grid_h - col_hdr_h) // rows)

    d.rectangle(clamp_rect(0, grid_y, w, grid_y + col_hdr_h, w, h), fill=(230, 232, 236, 255))
    d.rectangle(clamp_rect(0, grid_y, row_hdr_w, grid_bottom, w, h), fill=(230, 232, 236, 255))

    for c in range(cols):
        x0 = row_hdr_w + c * col_w
        if x0 >= w:
            break
        x1 = w if c == cols - 1 else min(w, x0 + col_w)
        sel = (active_cell and active_cell[0] == c) or any(r[0] <= c <= r[2] for r in (ranges or []))
        d.rectangle(clamp_rect(x0, grid_y, x1, grid_y + col_hdr_h, w, h), fill=(210, 232, 218, 255) if sel else (230, 232, 236, 255), outline=(191, 195, 201, 255))
        safe_text(d, (x0 + max(2, (x1 - x0) // 2 - 4), grid_y + 4), chr(ord("A") + (c % 26)), (33, 115, 70, 255) if sel else (55, 65, 81, 255), f_hdr)

    for r in range(rows):
        y0 = grid_y + col_hdr_h + r * row_h
        if y0 >= grid_bottom:
            break
        y1 = grid_bottom if r == rows - 1 else min(grid_bottom, y0 + row_h)
        if y1 <= y0:
            continue
        sel = (active_cell and active_cell[1] == r) or any(rg[1] <= r <= rg[3] for rg in (ranges or []))
        d.rectangle(clamp_rect(0, y0, row_hdr_w, y1, w, h), fill=(210, 232, 218, 255) if sel else (230, 232, 236, 255), outline=(191, 195, 201, 255))
        safe_text(d, (12, y0 + max(0, (y1 - y0) // 2 - 6)), str(r + 1), (33, 115, 70, 255) if sel else (55, 65, 81, 255), f_hdr)
        for c in range(cols):
            x0 = row_hdr_w + c * col_w
            if x0 >= w:
                break
            x1 = w if c == cols - 1 else min(w, x0 + col_w)
            bg = (cell_styles or {}).get((c, r), {}).get("bg", (255, 255, 255, 255))
            d.rectangle(clamp_rect(x0, y0, x1, y1, w, h), fill=bg, outline=(212, 216, 221, 255))

    for (c1, r1, c2, r2) in (ranges or []):
        x0 = row_hdr_w + c1 * col_w
        y0 = grid_y + col_hdr_h + r1 * row_h
        x1 = w if c2 >= cols - 1 else row_hdr_w + (c2 + 1) * col_w
        y1 = grid_bottom if r2 >= rows - 1 else grid_y + col_hdr_h + (r2 + 1) * row_h
        rect = clamp_rect(x0, y0, x1, y1, w, h)
        if rect[2] > rect[0] and rect[3] > rect[1]:
            d.rectangle(rect, fill=(217, 234, 211, 255), outline=(33, 115, 70, 255), width=3)
            d.rectangle(clamp_rect(x1 - 5, y1 - 5, x1 + 2, y1 + 2, w, h), fill=(33, 115, 70, 255))

    if active_cell:
        c, r = active_cell
        if 0 <= c < cols and 0 <= r < rows:
            x0 = row_hdr_w + c * col_w
            y0 = grid_y + col_hdr_h + r * row_h
            x1 = w if c == cols - 1 else row_hdr_w + (c + 1) * col_w
            y1 = grid_bottom if r == rows - 1 else grid_y + col_hdr_h + (r + 1) * row_h
            rect = clamp_rect(x0, y0, x1, y1, w, h)
            if rect[2] > rect[0] and rect[3] > rect[1]:
                d.rectangle(rect, fill=(255, 255, 255, 255), outline=(33, 115, 70, 255), width=3)
                d.rectangle(clamp_rect(x1 - 5, y1 - 5, x1 + 2, y1 + 2, w, h), fill=(33, 115, 70, 255))

    for (c, r), txt in (cell_texts or {}).items():
        if 0 <= c < cols and 0 <= r < rows:
            x0 = row_hdr_w + c * col_w
            y0 = grid_y + col_hdr_h + r * row_h
            x1 = w if c == cols - 1 else row_hdr_w + (c + 1) * col_w
            st = (cell_styles or {}).get((c, r), {})
            safe_text(d, (x0 + 6, y0 + 3), str(txt), st.get("fg", (17, 24, 39, 255)), f_bold if st.get("bold") or r == 0 else f_ui)
            if show_filter_arrows and r == 0 and (x1 - x0) > 28:
                bx, by = x1 - 14, y0 + 4
                d.rectangle(clamp_rect(bx, by, x1 - 3, by + 13, w, h), fill=(229, 231, 235, 255), outline=(156, 163, 175, 255))
                d.polygon([(bx + 3, by + 4), (bx + 9, by + 4), (bx + 6, by + 9)], fill=(55, 65, 81, 255))

    if chart_type:
        cx0, cy0, cx1, cy1 = w - 185, grid_y + 24, w - 10, grid_bottom - 6
        if cx1 - cx0 > 95 and cy1 - cy0 > 65:
            d.rectangle(clamp_rect(cx0, cy0, cx1, cy1, w, h), fill=(248, 250, 252, 255), outline=(148, 163, 184, 255), width=2)
            if chart_type == "pie":
                rad = min((cx1 - cx0) // 2 - 14, (cy1 - cy0) // 2 - 10)
                mx, my = (cx0 + cx1) // 2, (cy0 + cy1) // 2
                box = [mx - rad, my - rad, mx + rad, my + rad]
                d.pieslice(box, 0, 140, fill=(37, 99, 235, 255), outline=(255, 255, 255, 255))
                d.pieslice(box, 140, 250, fill=(22, 163, 74, 255), outline=(255, 255, 255, 255))
                d.pieslice(box, 250, 360, fill=(234, 88, 12, 255), outline=(255, 255, 255, 255))
            else:
                bars = [0.45, 0.85, 0.62, 0.95]
                cols_b = [(37, 99, 235, 255), (22, 163, 74, 255), (234, 88, 12, 255), (124, 58, 237, 255)]
                bw = max(8, (cx1 - cx0 - 28) // len(bars))
                for idx, (val, col) in enumerate(zip(bars, cols_b)):
                    bx0 = cx0 + 14 + idx * (bw + 4)
                    by1 = cy1 - 10
                    by0 = int(by1 - val * max(14, (cy1 - cy0 - 24)))
                    d.rectangle(clamp_rect(bx0, by0, bx0 + bw - 2, by1, w, h), fill=col)

    if show_tabs:
        ty = max(0, h - tabs_h)
        d.rectangle(clamp_rect(0, ty, w, h, w, h), fill=(238, 240, 243, 255), outline=(191, 195, 201, 255))
        tx = 42
        for idx, label in enumerate(("Feuil1", "Feuil2", "Feuil3")):
            tw = 68
            if tx + tw > w - 6:
                break
            is_act = idx == 0
            d.rectangle(clamp_rect(tx, ty + 3, tx + tw, h - 2, w, h), fill=(255, 255, 255, 255) if is_act else (225, 228, 232, 255), outline=(180, 185, 192, 255))
            if is_act:
                d.line([(tx, h - 3), (tx + tw, h - 3)], fill=(33, 115, 70, 255), width=3)
            safe_text(d, (tx + 12, ty + 5), label, (33, 115, 70, 255) if is_act else (75, 85, 99, 255), f_bold if is_act else f_ui)
            tx += tw + 4
        if highlight_tabs:
            d.rectangle(clamp_rect(38, ty + 1, min(w - 2, tx + 10), h - 1, w, h), outline=(220, 38, 38, 255), width=3)

    return img


# ==============================================================================
# 3. ANALYSE PROFONDE (SLIDE + BLOCS + PAIRES D'ASSOCIATION)
# ==============================================================================

def parse_float(val, default=0.0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def analyze_module_deep(module_dir: Path) -> dict:
    blocs_by_page = {}
    slides_meta = {}

    for page_js in sorted((module_dir / "javascript").glob("page*.js")):
        content = page_js.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"poff\[(\d+)\]\s*=\s*\"(.*?)\"\s*;", content, re.S):
            pnum = int(m.group(1))
            raw_js = m.group(2)
            try:
                xml_str = bytes(raw_js, "utf-8").decode("unicode_escape")
            except Exception:
                xml_str = raw_js.replace('\\"', '"').replace("\\/", "/")

            meta = slides_meta.setdefault(pnum, {"page": pnum, "fonds": [], "texts": [], "qcm_correct": [], "inputs": [], "associations": []})
            blocs = blocs_by_page.setdefault(pnum, [])

            try:
                root = ET.fromstring(xml_str)
            except ET.ParseError:
                continue

            for tag in ("fond", "fond2", "prefond"):
                node = root.find(f"./{tag}/data")
                if node is not None and node.text:
                    p = node.text.strip().replace("\\", "/")
                    meta["fonds"].append(p)

            for bloc in root.findall("./bloc"):
                btype = (bloc.findtext("type") or "").strip()
                src = (bloc.findtext("src") or "").strip().replace("\\", "/")
                c2 = (bloc.findtext("contenu2") or "").strip().replace("\\", "/")
                boite = (bloc.findtext("boite") or "").strip()
                ids = (bloc.findtext("ids") or "").strip()
                x = parse_float(bloc.findtext("x"), 0.0)
                y = parse_float(bloc.findtext("y"), 0.0)
                w = max(24, int(parse_float(bloc.findtext("w"), 420)))
                h = max(24, int(parse_float(bloc.findtext("h"), 195)))
                txt = strip_html(bloc.findtext("text") or "")

                b_info = {
                    "type": btype,
                    "ids": ids,
                    "src": src,
                    "contenu2": c2,
                    "boite": boite,
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "text": txt,
                }
                blocs.append(b_info)

                if btype in ("text", "textscrool") and txt:
                    meta["texts"].append(txt)
                elif btype == "qcm":
                    for opt in (o.strip() for o in txt.split(";") if o.strip()):
                        if opt.startswith("*"):
                            meta["qcm_correct"].append(opt[1:].strip())
                elif btype == "input" and txt:
                    meta["inputs"].append(txt)

    # Association géométrique étiquette <-> image sur les questions d'appariement
    image_contexts = {}
    for pnum, blocs in sorted(blocs_by_page.items()):
        meta = slides_meta[pnum]
        full_q_low = " ".join(meta["texts"]).lower()
        is_assoc = any(k in full_q_low for k in ("assoc", "assoss", "etiquette", "relier"))

        labels = [
            b for b in blocs
            if b["type"] in ("text", "drag", "label") and b["text"] and len(b["text"]) <= 40
            and not b["text"].endswith(":") and not b["text"].startswith("...")
        ]
        img_blocs = [b for b in blocs if b["src"] and Path(b["src"]).suffix.lower() in VALID_EXTS]

        for b in img_blocs:
            matched_label = None
            if is_assoc and labels:
                # Chercher l'étiquette la plus proche en distance euclidienne
                best = min(
                    labels,
                    key=lambda lb: math.hypot((lb["x"] + lb["w"] / 2) - (b["x"] + b["w"] / 2), (lb["y"] + lb["h"] / 2) - (b["y"] + b["h"] / 2)),
                )
                matched_label = best["text"]
                meta["associations"].append({"label": matched_label, "src": b["src"]})

            image_contexts.setdefault(b["src"], []).append({
                "page": pnum,
                "x": b["x"],
                "y": b["y"],
                "w": b["w"],
                "h": b["h"],
                "matched_label": matched_label,
                "texts": meta["texts"],
                "qcm_correct": meta["qcm_correct"],
                "inputs": meta["inputs"],
            })

        for f_rel in meta["fonds"]:
            image_contexts.setdefault(f_rel, []).append({
                "page": pnum,
                "x": 0, "y": 0, "w": 960, "h": 720,
                "matched_label": None,
                "texts": meta["texts"],
                "qcm_correct": meta["qcm_correct"],
                "inputs": meta["inputs"],
            })
            if f_rel.startswith("images/") and f_rel.endswith(".png") and "backbase" in f_rel:
                low_rel = f"images/low-{Path(f_rel).stem}.jpg"
                image_contexts.setdefault(low_rel, []).append({
                    "page": pnum,
                    "x": 0, "y": 0, "w": 240, "h": 180,
                    "matched_label": None,
                    "texts": meta["texts"],
                    "qcm_correct": meta["qcm_correct"],
                    "inputs": meta["inputs"],
                })

    return {"slides": [slides_meta[k] for k in sorted(slides_meta)], "image_contexts": image_contexts}


def detect_tool_from_label(label: str) -> str | None:
    k = normalize_key(label)
    if "fusion" in k:
        return "fusionner"
    if "rempliss" in k or "couleur" in k or "pot" in k:
        return "remplissage"
    if "bordur" in k or "cadre" in k:
        return "bordure"
    if "align" in k or "centr" in k:
        return "alignement"
    return None


def generate_precise_image(dst: Path, img_rel: str, ctx_list: list, qcm_id: str) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    name = dst.name.lower()
    w = max(c["w"] for c in ctx_list)
    h = max(c["h"] for c in ctx_list)

    labels = [c["matched_label"] for c in ctx_list if c.get("matched_label")]
    all_texts = " ".join(" ".join(c["texts"]) for c in ctx_list)
    all_corr = [a for c in ctx_list for a in c["qcm_correct"]]
    all_inp = [a for c in ctx_list for a in c["inputs"]]
    blob = f"{all_texts} {' '.join(all_corr)} {' '.join(all_inp)}"
    blob_low = blob.lower()

    f_xl = load_font(22, bold=True)
    f_md = load_font(14, bold=True)
    f_sm = load_font(12, bold=False)

    # Fonds
    if "backbase" in name or name == "fond-white.png":
        bw, bh = (480, 780) if "second" in name else (960, 720)
        if "low-" in name:
            bw, bh = max(120, bw // 4), max(90, bh // 4)
        img = Image.new("RGB", (bw, bh), (255, 255, 255) if name == "fond-white.png" else (244, 248, 252))
        d = ImageDraw.Draw(img)
        if name != "fond-white.png":
            band = 48 if "v4" in name else 36
            d.rectangle([0, 0, bw, band], fill=(4, 137, 177))
            d.rectangle([0, bh - 18, bw, bh], fill=(226, 238, 246))
        if dst.suffix.lower() in (".jpg", ".jpeg"):
            img.save(dst, "JPEG", quality=85)
        else:
            img.save(dst, "PNG")
        return "fond"

    # Icônes UI
    if name in ("matgreen0.png", "matgreen1.png", "carre0.png", "carre1.png"):
        checked = name.endswith("1.png")
        is_mat = name.startswith("matgreen")
        img = Image.new("RGBA", (44, 44), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([3, 3, 40, 40], radius=8 if is_mat else 2, fill=(0, 150, 136, 255) if (checked and is_mat) else (255, 255, 255, 255), outline=(0, 150, 136, 255) if is_mat else (80, 80, 80, 255), width=3)
        if checked:
            d.line([(11, 23), (18, 31), (33, 13)], fill=(255, 255, 255, 255) if is_mat else (22, 163, 74, 255), width=4)
        img.save(dst, "PNG")
        return "checkbox"

    if name == "mat-right.png":
        img = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        ImageDraw.Draw(img).polygon([(14, 9), (29, 20), (14, 31)], fill=(255, 255, 255, 255))
        img.save(dst, "PNG")
        return "arrow"

    if name == "caution.png":
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon([(32, 5), (60, 56), (4, 56)], fill=(255, 214, 0, 255), outline=(30, 41, 59, 255))
        d.rectangle([29, 22, 35, 40], fill=(30, 41, 59, 255))
        d.rectangle([29, 45, 35, 51], fill=(30, 41, 59, 255))
        img.save(dst, "PNG")
        return "caution"

    if name == "bilan.png":
        img = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([14, 10, 106, 110], radius=12, fill=(255, 255, 255, 255), outline=(4, 137, 177, 255), width=4)
        d.rectangle([14, 10, 106, 34], fill=(4, 137, 177, 255))
        for y in (52, 72, 92):
            d.line([(28, y), (92, y)], fill=(33, 115, 70, 255), width=4)
        img.save(dst, "PNG")
        return "bilan"

    if name in ("badge.png", "badgeno.png"):
        ok = name == "badge.png"
        img = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.ellipse([10, 10, 130, 130], fill=(22, 163, 74, 255) if ok else (220, 38, 38, 255), outline=(255, 255, 255, 255), width=4)
        safe_text(d, (46, 56), "BRAVO" if ok else "ESSAI", (255, 255, 255, 255), f_md)
        img.save(dst, "PNG")
        return "badge"

    if name == "ajax_loader_orange.gif":
        img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        ImageDraw.Draw(img).ellipse([4, 4, 28, 28], outline=(245, 158, 11, 255), width=4)
        img.save(dst, "GIF")
        return "loader"

    # Accueil
    if any(c["page"] == 0 for c in ctx_list):
        if name == "logo.png":
            lw, lh = max(200, w), max(100, h)
            img = Image.new("RGBA", (lw, lh), (255, 255, 255, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([8, 8, lw - 8, lh - 8], radius=14, fill=(33, 115, 70, 255))
            d.rectangle([22, 24, 68, lh - 24], fill=(24, 90, 55, 255), outline=(255, 255, 255, 255), width=2)
            safe_text(d, (38, lh // 2 - 12), "X", (255, 255, 255, 255), f_xl)
            safe_text(d, (82, lh // 2 - 20), "Excel 2016", (255, 255, 255, 255), f_md)
            safe_text(d, (82, lh // 2 + 4), f"QCM {qcm_id}", (209, 250, 229, 255), f_sm)
            img.save(dst, "PNG")
            return "logo"
        if w <= 190 and h <= 190:
            iw, ih = max(140, w), max(140, h)
            img = Image.new("RGBA", (iw, ih), (255, 255, 255, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([12, 12, iw - 12, ih - 12], radius=22, fill=(33, 115, 70, 255))
            d.rectangle([42, 42, iw - 42, ih - 42], outline=(255, 255, 255, 255), width=3)
            safe_text(d, (iw // 2 - 8, ih // 2 - 12), "X", (255, 255, 255, 255), f_xl)
            img.save(dst, "PNG")
            return "icon_excel"

    # Vignettes d'association (Fusionner / Remplissage / Bordure / Alignement)
    for lbl in labels:
        tool = detect_tool_from_label(lbl)
        if tool:
            draw_tool_card(max(120, w), max(90, h), tool).save(dst, "PNG")
            return f"tool_{tool}"

    # Détection formule / plage / cellule / graphique / onglets
    m_form = re.search(
        r"(=\s*(?:SOMME|MOYENNE|MAX|MIN|SI|NB(?:\.SI|\.VIDE)?|PRODUIT|RANG)\s*\([^)]*\)|=[A-Za-z0-9_$+\-*/:()]+)",
        blob,
        re.I,
    )
    formula = m_form.group(1).strip() if m_form else ""

    m_rng = re.search(r"\b(\$?[A-Za-z]\$?\d+\s*:\s*\$?[A-Za-z]\$?\d+)\b", blob)
    rng_coords = range_ref_to_coords(m_rng.group(1).replace(" ", "")) if m_rng else None

    target_cell, name_box = None, "B4"
    for ans in all_inp + all_corr:
        mc = re.search(r"\b(\$?[A-Za-z]\$?\d+)\b", ans)
        if mc and ":" not in ans:
            coords = cell_ref_to_coords(mc.group(1))
            if coords:
                target_cell = coords
                name_box = mc.group(1).replace("$", "").upper()
                break

    chart_type = "pie" if "secteur" in blob_low else ("bar" if any(k in blob_low for k in ("graphique", "histogramme", "courbe")) else None)
    show_tabs = "onglet" in blob_low or any(c["page"] == 0 for c in ctx_list)
    show_filters = any(k in blob_low for k in ("trier", "tri ", "filtrer", "filtre"))

    cells = {}
    if formula:
        cells = {
            (0, 0): "Article", (1, 0): "Prix", (2, 0): "Qte", (3, 0): "Total",
            (0, 1): "PC",      (1, 1): "4500", (2, 1): "2",   (3, 1): "9000",
            (0, 2): "Ecran",   (1, 2): "1200", (2, 2): "3",   (3, 2): "3600",
            (3, 4): formula,
        }
        if not target_cell:
            target_cell, name_box = (3, 4), "D5"

    img = draw_excel_grid(
        w=max(360, min(620, w)),
        h=max(185, min(340, h)),
        name_box=name_box,
        formula_text=formula,
        cols=6 if rng_coords else 5,
        rows=6,
        active_cell=target_cell if not rng_coords else None,
        ranges=[rng_coords] if rng_coords else [],
        cell_texts=cells,
        show_tabs=show_tabs,
        highlight_tabs="onglet" in blob_low,
        chart_type=chart_type,
        show_filter_arrows=show_filters,
    )
    img.save(dst, "PNG")
    return "excel_grid"


def sync_extracted(qcm_root: Path, qid: str, module_dir: Path):
    extracted = qcm_root / f"{qid}_corrige" / qid
    if extracted.exists():
        shutil.copytree(module_dir, extracted, dirs_exist_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Analyse approfondie et génération d'images précises pour tous les QCM.")
    parser.add_argument("--root", default=DEFAULT_REPO_ROOT)
    parser.add_argument("--qcm-dir", default=DEFAULT_QCM_DIR)
    parser.add_argument("--qcm", nargs="+", default=None)
    args = parser.parse_args()

    qcm_root = (Path(args.root) / args.qcm_dir).resolve()
    qcm_ids = args.qcm or [
        p.name for p in sorted(qcm_root.iterdir(), key=lambda x: (not x.name.isdigit(), int(x.name) if x.name.isdigit() else x.name))
        if p.is_dir() and re.fullmatch(r"\d+", p.name) and (p / "javascript").exists()
    ]

    global_audit = []
    for qid in qcm_ids:
        mod_dir = qcm_root / str(qid)
        if not mod_dir.exists():
            continue
        analysis = analyze_module_deep(mod_dir)
        generated = []
        for img_rel, ctx_list in sorted(analysis["image_contexts"].items()):
            dst = (mod_dir / img_rel).resolve()
            if dst.is_dir() or dst.suffix.lower() not in VALID_EXTS:
                continue
            kind = generate_precise_image(dst, img_rel, ctx_list, str(qid))
            generated.append({
                "image": img_rel,
                "kind": kind,
                "pages": sorted({c["page"] for c in ctx_list}),
                "labels": sorted({c["matched_label"] for c in ctx_list if c.get("matched_label")}),
            })

        sync_extracted(qcm_root, str(qid), mod_dir)

        zip_base = qcm_root / f"{qid}_corrige"
        tmp_pack = qcm_root / f"_tmp_pack_{qid}"
        if tmp_pack.exists():
            shutil.rmtree(tmp_pack)
        shutil.copytree(mod_dir, tmp_pack / str(qid), ignore=shutil.ignore_patterns("_backup_avant_fix", "*.json", "*.py"))
        zip_path = shutil.make_archive(str(zip_base), "zip", root_dir=tmp_pack)
        shutil.rmtree(tmp_pack)

        audit_mod = {"qcm": str(qid), "images_generated": len(generated), "zip": zip_path, "details": generated}
        (mod_dir / "audit_precis_qcm.json").write_text(json.dumps(audit_mod, indent=2, ensure_ascii=False), encoding="utf-8")
        global_audit.append(audit_mod)
        print(f"[OK] QCM {qid} -> {len(generated)} images précises | ZIP: {Path(zip_path).name}")

    (qcm_root / "audit_global_precis.json").write_text(json.dumps(global_audit, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()