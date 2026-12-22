import argparse
import html
import json
import os
import re
import shutil
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

DEFAULT_REPO_ROOT = r"C:\Users\mohamed\Documents\GitHub\PROF_BNO_LYASSAMIN"
DEFAULT_WWW_REL = r"www"

VALID_ASSET_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp"}


# ==============================================================================
# 1. OUTILS GRAPHIQUES & POLICES
# ==============================================================================

def make_solid_png(width: int, height: int, rgba: tuple) -> bytes:
    """Fallback PNG valide sans dépendance externe si Pillow n'est pas installé."""
    r, g, b, a = rgba
    raw_row = b"\x00" + bytes([r, g, b, a]) * width
    compressed = zlib.compress(raw_row * height, level=9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")


def load_font(size: int, bold: bool = False):
    try:
        from PIL import ImageFont
        candidates = (
            [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
            if bold
            else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
        )
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size=size)
        return ImageFont.load_default()
    except Exception:
        return None


def safe_text(draw, xy, text: str, fill, font=None):
    """Écrit du texte ASCII sûr dans PIL pour éviter tout glyphe corrompu."""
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


def cell_ref_to_coords(cell_ref: str):
    """Convertit 'B4' -> (1, 3) (col_idx, row_idx) 0-indexed."""
    m = re.match(r"^\$?([A-Za-z])\$?(\d+)$", cell_ref.strip())
    if not m:
        return None
    col = ord(m.group(1).upper()) - ord("A")
    row = int(m.group(2)) - 1
    if 0 <= col < 10 and 0 <= row < 15:
        return (col, row)
    return None


def range_ref_to_coords(range_ref: str):
    """Convertit 'B2:C5' -> (1, 1, 2, 4)."""
    parts = range_ref.split(":")
    if len(parts) != 2:
        return None
    c1 = cell_ref_to_coords(parts[0])
    c2 = cell_ref_to_coords(parts[1])
    if c1 and c2:
        return (min(c1[0], c2[0]), min(c1[1], c2[1]), max(c1[0], c2[0]), max(c1[1], c2[1]))
    return None


def clamp_rect(x0, y0, x1, y1, max_w, max_h):
    x0 = max(0, min(int(x0), max_w))
    y0 = max(0, min(int(y0), max_h))
    x1 = max(x0, min(int(x1), max_w))
    y1 = max(y0, min(int(y1), max_h))
    return [x0, y0, x1, y1]


def draw_excel_ui(
    w: int = 440,
    h: int = 200,
    name_box: str = "A1",
    formula_text: str = "",
    cols: int = 5,
    rows: int = 6,
    active_cell=None,
    ranges=None,
    cell_texts=None,
    show_tabs: bool = False,
    highlight_tabs: bool = False,
    chart_mode: bool = False,
):
    from PIL import Image, ImageDraw

    w = max(220, int(w))
    h = max(140, int(h))
    cols = max(1, int(cols))
    rows = max(1, int(rows))

    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    f_ui = load_font(12, bold=False)
    f_bold = load_font(12, bold=True)
    f_hdr = load_font(11, bold=True)

    # Bandeau Excel 2016 + Barre de formule
    top_bar_h = min(24, h // 5)
    fb_h = min(26, max(16, (h - top_bar_h) // 5))
    draw.rectangle(clamp_rect(0, 0, w, top_bar_h, w, h), fill=(33, 115, 70, 255))
    safe_text(draw, (10, 4), "Classeur1 - Microsoft Excel", (255, 255, 255, 255), f_bold)

    y_fb = top_bar_h
    draw.rectangle(clamp_rect(0, y_fb, w, y_fb + fb_h, w, h), fill=(243, 244, 246, 255), outline=(209, 213, 219, 255))
    draw.rectangle(clamp_rect(6, y_fb + 3, 76, y_fb + fb_h - 3, w, h), fill=(255, 255, 255, 255), outline=(156, 163, 175, 255))
    safe_text(draw, (22, y_fb + 5), name_box, (17, 24, 39, 255), f_bold)
    safe_text(draw, (84, y_fb + 5), "fx", (107, 114, 128, 255), f_bold)
    draw.rectangle(clamp_rect(106, y_fb + 3, w - 6, y_fb + fb_h - 3, w, h), fill=(255, 255, 255, 255), outline=(209, 213, 219, 255))
    if formula_text:
        safe_text(draw, (112, y_fb + 5), formula_text[:48], (17, 24, 39, 255), f_ui)

    # Grille (coordonnées normalisées pour éviter tout y1 < y0)
    grid_y = y_fb + fb_h
    tabs_h = min(26, max(16, h // 8)) if show_tabs else 0
    grid_bottom = max(grid_y + 24, h - tabs_h)
    grid_h = grid_bottom - grid_y

    row_hdr_w = min(36, max(20, w // 8))
    col_hdr_h = min(22, max(12, grid_h // 5))
    usable_w = max(20, w - row_hdr_w)
    usable_h = max(12, grid_h - col_hdr_h)
    col_w = max(8, usable_w // cols)
    row_h = max(6, usable_h // rows)

    draw.rectangle(clamp_rect(0, grid_y, w, grid_y + col_hdr_h, w, h), fill=(230, 232, 236, 255))
    draw.rectangle(clamp_rect(0, grid_y, row_hdr_w, grid_bottom, w, h), fill=(230, 232, 236, 255))
    draw.rectangle(clamp_rect(0, grid_y, row_hdr_w, grid_y + col_hdr_h, w, h), outline=(191, 195, 201, 255))

    for c in range(cols):
        x0 = row_hdr_w + c * col_w
        if x0 >= w:
            break
        x1 = w if c == cols - 1 else min(w, x0 + col_w)
        sel = (active_cell and active_cell[0] == c) or any(r[0] <= c <= r[2] for r in (ranges or []))
        draw.rectangle(
            clamp_rect(x0, grid_y, x1, grid_y + col_hdr_h, w, h),
            fill=(210, 232, 218, 255) if sel else (230, 232, 236, 255),
            outline=(191, 195, 201, 255),
        )
        safe_text(
            draw,
            (x0 + max(1, (x1 - x0) // 2 - 4), grid_y + 4),
            chr(ord("A") + (c % 26)),
            (33, 115, 70, 255) if sel else (55, 65, 81, 255),
            f_hdr,
        )

    for r in range(rows):
        y0 = grid_y + col_hdr_h + r * row_h
        if y0 >= grid_bottom:
            break
        y1 = grid_bottom if r == rows - 1 else min(grid_bottom, y0 + row_h)
        if y1 <= y0:
            continue
        sel = (active_cell and active_cell[1] == r) or any(rg[1] <= r <= rg[3] for rg in (ranges or []))
        draw.rectangle(
            clamp_rect(0, y0, row_hdr_w, y1, w, h),
            fill=(210, 232, 218, 255) if sel else (230, 232, 236, 255),
            outline=(191, 195, 201, 255),
        )
        safe_text(draw, (10, y0 + max(0, (y1 - y0) // 2 - 6)), str(r + 1), (33, 115, 70, 255) if sel else (55, 65, 81, 255), f_hdr)
        for c in range(cols):
            x0 = row_hdr_w + c * col_w
            if x0 >= w:
                break
            x1 = w if c == cols - 1 else min(w, x0 + col_w)
            draw.rectangle(clamp_rect(x0, y0, x1, y1, w, h), fill=(255, 255, 255, 255), outline=(212, 216, 221, 255))

    for (c1, r1, c2, r2) in (ranges or []):
        x0 = row_hdr_w + c1 * col_w
        y0 = grid_y + col_hdr_h + r1 * row_h
        x1 = w if c2 >= cols - 1 else row_hdr_w + (c2 + 1) * col_w
        y1 = grid_bottom if r2 >= rows - 1 else grid_y + col_hdr_h + (r2 + 1) * row_h
        rect = clamp_rect(x0, y0, x1, y1, w, h)
        if rect[2] > rect[0] and rect[3] > rect[1]:
            draw.rectangle(rect, fill=(217, 234, 211, 255), outline=(33, 115, 70, 255), width=3)
            fx1 = w if c1 >= cols - 1 else row_hdr_w + (c1 + 1) * col_w
            fy1 = grid_bottom if r1 >= rows - 1 else grid_y + col_hdr_h + (r1 + 1) * row_h
            inner = clamp_rect(x0 + 2, y0 + 2, fx1 - 2, fy1 - 2, w, h)
            if inner[2] > inner[0] and inner[3] > inner[1]:
                draw.rectangle(inner, fill=(255, 255, 255, 255))
            handle = clamp_rect(x1 - 5, y1 - 5, x1 + 2, y1 + 2, w, h)
            draw.rectangle(handle, fill=(33, 115, 70, 255))

    if active_cell:
        c, r = active_cell
        if 0 <= c < cols and 0 <= r < rows:
            x0 = row_hdr_w + c * col_w
            y0 = grid_y + col_hdr_h + r * row_h
            x1 = w if c == cols - 1 else row_hdr_w + (c + 1) * col_w
            y1 = grid_bottom if r == rows - 1 else grid_y + col_hdr_h + (r + 1) * row_h
            rect = clamp_rect(x0, y0, x1, y1, w, h)
            if rect[2] > rect[0] and rect[3] > rect[1]:
                draw.rectangle(rect, fill=(255, 255, 255, 255), outline=(33, 115, 70, 255), width=3)
                draw.rectangle(clamp_rect(x1 - 5, y1 - 5, x1 + 2, y1 + 2, w, h), fill=(33, 115, 70, 255))

    for (c, r), txt in (cell_texts or {}).items():
        if 0 <= c < cols and 0 <= r < rows:
            x0 = row_hdr_w + c * col_w
            y0 = grid_y + col_hdr_h + r * row_h
            if x0 < w - 4 and y0 < grid_bottom - 4:
                safe_text(draw, (x0 + 5, y0 + 3), str(txt), (17, 24, 39, 255), f_ui)

    if chart_mode:
        cx0, cy0, cx1, cy1 = w - 185, grid_y + 26, w - 12, grid_bottom - 8
        if cx1 - cx0 > 90 and cy1 - cy0 > 60:
            draw.rectangle(clamp_rect(cx0, cy0, cx1, cy1, w, h), fill=(248, 250, 252, 255), outline=(148, 163, 184, 255), width=2)
            bars = [0.45, 0.85, 0.65, 0.95]
            colors = [(37, 99, 235, 255), (22, 163, 74, 255), (234, 88, 12, 255), (124, 58, 237, 255)]
            bw = max(6, (cx1 - cx0 - 30) // len(bars))
            for idx, (val, col) in enumerate(zip(bars, colors)):
                bx0 = cx0 + 14 + idx * (bw + 4)
                by1 = cy1 - 12
                by0 = int(by1 - val * max(12, (cy1 - cy0 - 26)))
                draw.rectangle(clamp_rect(bx0, by0, bx0 + bw - 2, by1, w, h), fill=col)

    if show_tabs:
        ty = max(0, h - tabs_h)
        draw.rectangle(clamp_rect(0, ty, w, h, w, h), fill=(238, 240, 243, 255), outline=(191, 195, 201, 255))
        tx = 42
        for idx, label in enumerate(("Feuil1", "Feuil2", "Feuil3")):
            tw = 68
            if tx + tw > w - 6:
                break
            is_act = idx == 0
            draw.rectangle(
                clamp_rect(tx, ty + 3, tx + tw, h - 2, w, h),
                fill=(255, 255, 255, 255) if is_act else (225, 228, 232, 255),
                outline=(180, 185, 192, 255),
            )
            if is_act:
                draw.line([(tx, h - 3), (tx + tw, h - 3)], fill=(33, 115, 70, 255), width=3)
            safe_text(draw, (tx + 12, ty + 5), label, (33, 115, 70, 255) if is_act else (75, 85, 99, 255), f_bold if is_act else f_ui)
            tx += tw + 4
        if highlight_tabs:
            draw.rectangle(clamp_rect(38, ty + 1, min(w - 2, tx + 10), h - 1, w, h), outline=(220, 38, 38, 255), width=3)

    return img


# ==============================================================================
# 2. ANALYSE XML DES QUESTIONS / RÉPONSES DE CHAQUE QCM
# ==============================================================================

def strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def analyze_page_js(page_js_path: Path) -> list:
    content = page_js_path.read_text(encoding="utf-8", errors="ignore")
    entries = []
    pattern = re.compile(r"poff\[(\d+)\]\s*=\s*\"(.*?)\"\s*;", re.S)

    for m in pattern.finditer(content):
        page_num = int(m.group(1))
        raw_js = m.group(2)
        try:
            xml_str = bytes(raw_js, "utf-8").decode("unicode_escape")
        except Exception:
            xml_str = raw_js.replace('\\"', '"').replace("\\/", "/")

        entry = {
            "page": page_num,
            "texts": [],
            "qcm_answers": [],
            "input_answers": [],
            "images": [],
        }

        try:
            root = ET.fromstring(xml_str)
        except ET.ParseError:
            entries.append(entry)
            continue

        for tag in ("fond", "fond2", "prefond"):
            node = root.find(f"./{tag}/data")
            if node is not None and node.text:
                p = node.text.strip().replace("\\", "/")
                entry["images"].append((p, 960, 720))
                if p.startswith("images/") and p.endswith(".png") and "backbase" in p:
                    entry["images"].append((f"images/low-{Path(p).stem}.jpg", 240, 180))

        for bloc in root.findall("./bloc"):
            btype = (bloc.findtext("type") or "").strip()
            src = (bloc.findtext("src") or "").strip().replace("\\", "/")
            c2 = (bloc.findtext("contenu2") or "").strip().replace("\\", "/")
            boite = (bloc.findtext("boite") or "").strip()
            try:
                w = int(float(bloc.findtext("w") or 420))
            except ValueError:
                w = 420
            try:
                h = int(float(bloc.findtext("h") or 190))
            except ValueError:
                h = 190
            text_clean = strip_html(bloc.findtext("text") or "")

            if src and Path(src).suffix.lower() in VALID_ASSET_EXTS:
                entry["images"].append((src, max(24, w), max(24, h)))
            if btype == "material-button" and c2 and Path(c2).suffix.lower() in VALID_ASSET_EXTS:
                entry["images"].append((c2 if "/" in c2 else f"images/{c2}", 40, 40))
            if btype == "bilanresult" and c2 and Path(c2).suffix.lower() in VALID_ASSET_EXTS:
                entry["images"].append((c2 if "/" in c2 else f"images/{c2}", 120, 120))
            if boite in ("matgreen", "carre"):
                entry["images"].append((f"fx/qcm/{boite}0.png", 44, 44))
                entry["images"].append((f"fx/qcm/{boite}1.png", 44, 44))

            if btype in ("text", "textscrool") and text_clean:
                entry["texts"].append(text_clean)
            elif btype == "qcm":
                opts = [o.strip() for o in text_clean.split(";") if o.strip()]
                for o in opts:
                    if o.startswith("*"):
                        entry["qcm_answers"].append(o[1:].strip())
            elif btype == "input" and text_clean:
                entry["input_answers"].append(text_clean)

        entries.append(entry)

    return entries


def build_dynamic_specs(entries: list) -> dict:
    """Construit une spécification visuelle sur mesure pour chaque image à partir des Q&R du module."""
    usage = {}
    for e in entries:
        for img_rel, w, h in e["images"]:
            usage.setdefault(img_rel, []).append({
                "page": e["page"],
                "w": w,
                "h": h,
                "texts": e["texts"],
                "qcm_answers": e["qcm_answers"],
                "input_answers": e["input_answers"],
            })

    specs = {}
    for img_rel, ctx_list in usage.items():
        name = Path(img_rel).name.lower()
        w = max(c["w"] for c in ctx_list)
        h = max(c["h"] for c in ctx_list)
        all_texts = " ".join(" ".join(c["texts"]) for c in ctx_list)
        all_qcm = [a for c in ctx_list for a in c["qcm_answers"]]
        all_inp = [a for c in ctx_list for a in c["input_answers"]]
        combined = f"{all_texts} {' '.join(all_qcm)} {' '.join(all_inp)}"
        combined_low = combined.lower()

        if "backbase" in name or name == "fond-white.png":
            specs[img_rel] = {
                "kind": "bg",
                "second": "second" in name,
                "low": "low-" in name,
                "v4": "v4" in name,
                "white": name == "fond-white.png",
            }
            continue
        if name == "logo.png":
            specs[img_rel] = {"kind": "logo", "w": max(180, w), "h": max(90, h)}
            continue
        if name == "caution.png":
            specs[img_rel] = {"kind": "caution"}
            continue
        if name == "bilan.png":
            specs[img_rel] = {"kind": "bilan"}
            continue
        if name == "mat-right.png":
            specs[img_rel] = {"kind": "arrow"}
            continue
        if name in ("matgreen0.png", "matgreen1.png", "carre0.png", "carre1.png"):
            specs[img_rel] = {"kind": "checkbox", "name": name}
            continue
        if name == "ajax_loader_orange.gif":
            specs[img_rel] = {"kind": "loader"}
            continue
        if any(c["page"] == 0 for c in ctx_list) and w <= 180 and h <= 180:
            specs[img_rel] = {"kind": "icon_excel", "w": max(120, w), "h": max(120, h)}
            continue

        formula_match = re.search(r"(=\s*[A-ZÉÈ]+\s*\([^)]*\)|=[A-Z0-9+\-*/$:()]+)", combined, re.I)
        formula_str = formula_match.group(1).strip() if formula_match else ""

        range_match = re.search(r"\b(\$?[A-Za-z]\$?\d+\s*:\s*\$?[A-Za-z]\$?\d+)\b", combined)
        range_coords = range_ref_to_coords(range_match.group(1).replace(" ", "")) if range_match else None

        target_cell = None
        name_box = "B3"
        for ans in all_inp + all_qcm:
            m_cell = re.search(r"\b(\$?[A-Za-z]\$?\d+)\b", ans)
            if m_cell and ":" not in ans:
                coords = cell_ref_to_coords(m_cell.group(1))
                if coords:
                    target_cell = coords
                    name_box = m_cell.group(1).replace("$", "").upper()
                    break

        multi_boxes = None
        if "plages" in combined_low and any(a.strip() == "3" for a in all_inp):
            multi_boxes = [(0, 0, 1, 1), (3, 1, 4, 2), (1, 4, 4, 5)]

        has_tabs = ("onglet" in combined_low) or any(c["page"] == 0 for c in ctx_list)
        has_chart = "graphique" in combined_low or "histogramme" in combined_low or "secteur" in combined_low

        if w <= 200 and h <= 130 and all_inp:
            specs[img_rel] = {
                "kind": "tip_box",
                "w": max(140, w),
                "h": max(95, h),
                "hint": f"Format : {all_inp[0]}",
            }
            continue

        sample_cells = {}
        if formula_str:
            sample_cells = {
                (0, 0): "Article", (1, 0): "Prix", (2, 0): "Qte", (3, 0): "Total",
                (0, 1): "PC",      (1, 1): "4500", (2, 1): "2",   (3, 1): "9000",
                (0, 2): "Ecran",   (1, 2): "1200", (2, 2): "3",   (3, 2): "3600",
                (0, 3): "Souris",  (1, 3): "80",   (2, 3): "5",   (3, 3): "400",
            }
            if not target_cell:
                target_cell = (3, 4)
                name_box = "D5"
            sample_cells[target_cell] = formula_str
        elif target_cell:
            sample_cells[target_cell] = "Valeur"

        specs[img_rel] = {
            "kind": "excel_grid",
            "w": max(340, min(600, w)),
            "h": max(175, min(340, h)),
            "name_box": name_box,
            "formula": formula_str,
            "active_cell": target_cell if not (range_coords or multi_boxes) else None,
            "ranges": multi_boxes if multi_boxes else ([range_coords] if range_coords else []),
            "cell_texts": sample_cells,
            "show_tabs": has_tabs,
            "highlight_tabs": "onglet" in combined_low,
            "chart_mode": has_chart,
        }

    specs.setdefault("fx/badges/Badge.png", {"kind": "badge", "ok": True})
    specs.setdefault("fx/badges/BadgeNo.png", {"kind": "badge", "ok": False})
    specs.setdefault("css/ajax_loader_orange.gif", {"kind": "loader"})
    return specs


def render_from_spec(dst: Path, spec: dict, force: bool = True) -> bool:
    if dst.exists() and dst.is_dir():
        return False
    if dst.suffix.lower() not in VALID_ASSET_EXTS:
        return False
    if not force and dst.exists() and dst.stat().st_size > 1500:
        return False

    dst.parent.mkdir(parents=True, exist_ok=True)
    kind = spec.get("kind", "excel_grid")

    try:
        from PIL import Image, ImageDraw
        has_pil = True
    except ImportError:
        has_pil = False

    if not has_pil:
        dst.write_bytes(make_solid_png(320, 160, (244, 248, 252, 255)))
        return True

    f_xl = load_font(22, bold=True)
    f_md = load_font(14, bold=True)
    f_sm = load_font(12, bold=False)

    if kind == "bg":
        w, h = (480, 780) if spec.get("second") else (960, 720)
        if spec.get("low"):
            w, h = max(120, w // 4), max(90, h // 4)
        img = Image.new("RGB", (w, h), (255, 255, 255) if spec.get("white") else (244, 248, 252))
        d = ImageDraw.Draw(img)
        if not spec.get("white"):
            band = 48 if spec.get("v4") else 36
            d.rectangle([0, 0, w, band], fill=(4, 137, 177))
            d.rectangle([0, h - 18, w, h], fill=(226, 238, 246))
        if dst.suffix.lower() in (".jpg", ".jpeg"):
            img.save(dst, "JPEG", quality=85)
        else:
            img.save(dst, "PNG")
        return True

    if kind == "logo":
        w, h = max(180, int(spec.get("w", 220))), max(90, int(spec.get("h", 110)))
        img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=14, fill=(33, 115, 70, 255))
        d.rectangle([18, 20, 62, h - 20], fill=(24, 90, 55, 255), outline=(255, 255, 255, 255), width=2)
        safe_text(d, (33, h // 2 - 12), "X", (255, 255, 255, 255), f_xl)
        safe_text(d, (74, h // 2 - 18), "Excel 2016", (255, 255, 255, 255), f_md)
        safe_text(d, (74, h // 2 + 4), "Auto-evaluation", (209, 250, 229, 255), f_sm)
        img.save(dst, "PNG")
        return True

    if kind == "icon_excel":
        w, h = max(120, int(spec.get("w", 140))), max(120, int(spec.get("h", 140)))
        img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=20, fill=(33, 115, 70, 255))
        d.rectangle([34, 34, w - 34, h - 34], outline=(255, 255, 255, 255), width=3)
        safe_text(d, (w // 2 - 8, h // 2 - 12), "X", (255, 255, 255, 255), f_xl)
        img.save(dst, "PNG")
        return True

    if kind == "checkbox":
        nm = spec["name"]
        checked = nm.endswith("1.png")
        is_mat = nm.startswith("matgreen")
        img = Image.new("RGBA", (44, 44), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        radius = 8 if is_mat else 2
        outline = (0, 150, 136, 255) if is_mat else (80, 80, 80, 255)
        fill = (0, 150, 136, 255) if (checked and is_mat) else (255, 255, 255, 255)
        d.rounded_rectangle([3, 3, 40, 40], radius=radius, fill=fill, outline=outline, width=3)
        if checked:
            stroke = (255, 255, 255, 255) if is_mat else (22, 163, 74, 255)
            d.line([(11, 23), (18, 31), (33, 13)], fill=stroke, width=4)
        img.save(dst, "PNG")
        return True

    if kind == "arrow":
        img = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon([(14, 9), (29, 20), (14, 31)], fill=(255, 255, 255, 255))
        img.save(dst, "PNG")
        return True

    if kind == "caution":
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon([(32, 5), (60, 56), (4, 56)], fill=(255, 214, 0, 255), outline=(30, 41, 59, 255))
        d.rectangle([29, 22, 35, 40], fill=(30, 41, 59, 255))
        d.rectangle([29, 45, 35, 51], fill=(30, 41, 59, 255))
        img.save(dst, "PNG")
        return True

    if kind == "bilan":
        img = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([14, 10, 106, 110], radius=12, fill=(255, 255, 255, 255), outline=(4, 137, 177, 255), width=4)
        d.rectangle([14, 10, 106, 34], fill=(4, 137, 177, 255))
        for y in (52, 72, 92):
            d.line([(28, y), (92, y)], fill=(33, 115, 70, 255), width=4)
        img.save(dst, "PNG")
        return True

    if kind == "badge":
        ok = spec.get("ok", True)
        img = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        col = (22, 163, 74, 255) if ok else (220, 38, 38, 255)
        d.ellipse([10, 10, 130, 130], fill=col, outline=(255, 255, 255, 255), width=4)
        safe_text(d, (46, 56), "BRAVO" if ok else "ESSAI", (255, 255, 255, 255), f_md)
        img.save(dst, "PNG")
        return True

    if kind == "loader":
        img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.ellipse([4, 4, 28, 28], outline=(245, 158, 11, 255), width=4)
        img.save(dst, "GIF")
        return True

    if kind == "tip_box":
        w, h = max(140, int(spec.get("w", 170))), max(95, int(spec.get("h", 100)))
        img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([6, 8, w - 6, h - 8], radius=10, fill=(254, 249, 195, 255), outline=(202, 138, 4, 255), width=2)
        safe_text(d, (16, 22), "Indice :", (133, 77, 14, 255), f_md)
        safe_text(d, (16, 48), spec.get("hint", "Saisie Excel"), (17, 24, 39, 255), f_sm)
        img.save(dst, "PNG")
        return True

    img = draw_excel_ui(
        w=spec.get("w", 440),
        h=spec.get("h", 200),
        name_box=spec.get("name_box", "A1"),
        formula_text=spec.get("formula", ""),
        cols=6 if spec.get("ranges") else 5,
        rows=6,
        active_cell=spec.get("active_cell"),
        ranges=spec.get("ranges"),
        cell_texts=spec.get("cell_texts"),
        show_tabs=spec.get("show_tabs", False),
        highlight_tabs=spec.get("highlight_tabs", False),
        chart_mode=spec.get("chart_mode", False),
    )
    img.save(dst, "PNG")
    return True


# ==============================================================================
# 3. CORRECTION HTML / CSS / JS & POOL GLOBAL
# ==============================================================================

def build_pool_index(repo_root: Path, www_dir: Path) -> dict:
    index = {}
    if not www_dir.exists():
        return index
    for dirpath, _, filenames in os.walk(www_dir):
        if "_backup_avant_fix" in dirpath or "_tmp_pack_" in dirpath or "_corrige" in dirpath:
            continue
        for fn in filenames:
            p = Path(dirpath) / fn
            if p.suffix.lower() not in VALID_ASSET_EXTS:
                continue
            if p.stat().st_size < 1500:
                continue
            rel = str(p.relative_to(repo_root)).replace("\\", "/")
            index.setdefault(fn.lower(), []).append({"abs": p.resolve(), "rel": rel})
    return index


def patch_module_code(module_dir: Path, backup_dir: Path) -> list:
    logs = []
    backup_dir.mkdir(parents=True, exist_ok=True)

    def backup(p: Path):
        dst = backup_dir / p.relative_to(module_dir)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(p, dst)

    for html_file in module_dir.glob("*.html"):
        content = html_file.read_text(encoding="utf-8", errors="ignore")
        new_content, count = re.subn(
            r'<style id="theme-pastel-complet">.*?</style>\s*',
            "",
            content,
            flags=re.S | re.I,
        )
        if count > 0:
            backup(html_file)
            html_file.write_text(new_content, encoding="utf-8")
            logs.append(f"{html_file.name}: CSS intrusif supprime")

    css_file = module_dir / "css" / "ludiscape.css"
    if css_file.exists():
        content = css_file.read_text(encoding="utf-8", errors="ignore")
        new_content = content.replace("https://err.freewebhostingarea.com/404.html", "../fx/transparent.png")
        if new_content != content:
            backup(css_file)
            css_file.write_text(new_content, encoding="utf-8")
            logs.append("css/ludiscape.css: URLs 404 remplacees")

    for ludi_js in (module_dir / "javascript").glob("ludiscape*.js"):
        bkp = backup_dir / "javascript" / ludi_js.name
        if bkp.exists():
            shutil.copy2(bkp, ludi_js)
        content = ludi_js.read_text(encoding="utf-8", errors="ignore")
        updated = content

        updated = re.sub(
            r"function\s+objetzoom\s*\(\s*obj\s*,\s*e_x\s*,\s*e_y\s*\)\s*\{",
            "function objetzoom(obj,e_x,e_y){if(typeof obj==='undefined'||obj==null){return false;}",
            updated,
            count=1,
        )
        updated = re.sub(
            r'(\$\("#starD"\s*\+\s*obj\.id\)\.fadeIn\(\);)',
            r"if(typeof obj!=='undefined'&&obj!=null){\1}",
            updated,
        )
        updated = updated.replace(
            'paint=(setInterval("verifPage()",500));',
            'var paintVerifPage=(setInterval("verifPage()",500));',
        )
        updated = re.sub(
            r"(function\s+getMinimalBilan\s*\(\s*obj\s*,\s*r\s*\)\s*\{[\s\S]*?)CObjets\[i\]\.remarque(\s*(?!=[^=]))",
            r"\1(obj?obj.remarque:'')\2",
            updated,
            count=1,
        )
        updated = re.sub(r"\bobj\.getX\(\)\s*=", "obj.x =", updated)
        updated = re.sub(r"\bobj\.getY\(\)\s*=", "obj.y =", updated)

        if updated != content:
            backup(ludi_js)
            ludi_js.write_text(updated, encoding="utf-8")
            logs.append(f"javascript/{ludi_js.name}: gardes JS appliquees")

    scorm_js = module_dir / "javascript" / "scorm.js"
    if scorm_js.exists():
        content = scorm_js.read_text(encoding="utf-8", errors="ignore")
        updated = content.replace(
            "SetScormScore();",
            "if(typeof scormProcessScore!=='undefined'){SetScormScore(scormProcessScore);}",
        )
        if updated != content:
            backup(scorm_js)
            scorm_js.write_text(updated, encoding="utf-8")
            logs.append("javascript/scorm.js: SetScormScore(scormProcessScore)")

    return logs


# ==============================================================================
# 4. DÉCOUVERTE & TRAITEMENT DE TOUS LES MODULES QCM
# ==============================================================================

def discover_qcm_modules(www_dir: Path, filter_subpath: str = "") -> list:
    modules = []
    for page_js in sorted(www_dir.rglob("javascript/page*.js")):
        mod_dir = page_js.parent.parent
        if (
            "_backup_avant_fix" in mod_dir.parts
            or "_tmp_pack_" in mod_dir.name
            or mod_dir.name.endswith("_corrige")
            or any(part.endswith("_corrige") for part in mod_dir.parts)
        ):
            continue
        rel = str(mod_dir.relative_to(www_dir)).replace("\\", "/")
        if filter_subpath and filter_subpath.replace("\\", "/") not in rel:
            continue
        if mod_dir not in modules:
            modules.append(mod_dir)
    return modules


def process_one_module(repo_root: Path, module_dir: Path, pool_index: dict, force_images: bool = True, make_zip: bool = True) -> dict:
    mod_rel = str(module_dir.relative_to(repo_root)).replace("\\", "/")
    backup_dir = module_dir / "_backup_avant_fix"

    code_logs = patch_module_code(module_dir, backup_dir)

    page_files = sorted((module_dir / "javascript").glob("page*.js"))
    entries = []
    for pf in page_files:
        entries.extend(analyze_page_js(pf))

    specs = build_dynamic_specs(entries)

    copied = 0
    generated = 0
    details = []

    for img_rel, spec in sorted(specs.items()):
        dst = (module_dir / img_rel).resolve()
        if dst.is_dir() or dst.suffix.lower() not in VALID_ASSET_EXTS:
            continue

        hits = [
            h for h in pool_index.get(dst.name.lower(), [])
            if h["abs"] != dst and not force_images
        ]

        if hits and (not dst.exists() or dst.stat().st_size < 1500):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(hits[0]["abs"], dst)
            copied += 1
            details.append({"file": img_rel, "action": "copied", "from": hits[0]["rel"]})
        else:
            if render_from_spec(dst, spec, force=force_images):
                generated += 1
                details.append({"file": img_rel, "action": "generated_excel_schema", "kind": spec.get("kind")})

    zip_path = None
    if make_zip:
        zip_base = module_dir.parent / f"{module_dir.name}_corrige"
        tmp_pack = module_dir.parent / f"_tmp_pack_{module_dir.name}"
        if tmp_pack.exists():
            shutil.rmtree(tmp_pack)
        shutil.copytree(
            module_dir,
            tmp_pack / module_dir.name,
            ignore=shutil.ignore_patterns("_backup_avant_fix", "*.json", "*.py"),
        )
        zip_path = shutil.make_archive(str(zip_base), "zip", root_dir=tmp_pack)
        shutil.rmtree(tmp_pack)

    summary = {
        "module": mod_rel,
        "pages_count": len(entries),
        "code_fixes": code_logs,
        "images_copied": copied,
        "images_generated": generated,
        "zip_archive": zip_path,
        "questions_summary": [
            {
                "page": e["page"],
                "texts": e["texts"],
                "qcm_answers": e["qcm_answers"],
                "input_answers": e["input_answers"],
            }
            for e in entries
            if e["qcm_answers"] or e["input_answers"]
        ],
    }
    (module_dir / "rapport_complet_qcm.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[OK] {mod_rel} | Pages: {len(entries)} | Fix JS/CSS: {len(code_logs)} | Images creees: {generated} | ZIP: {Path(zip_path).name if zip_path else 'non'}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Répare et génère les images compatibles pour TOUS les QCM Ludiscape.")
    parser.add_argument("--root", default=DEFAULT_REPO_ROOT, help="Racine du dépôt GitHub")
    parser.add_argument("--www", default=DEFAULT_WWW_REL, help="Dossier www relatif à la racine")
    parser.add_argument("--filter", default="chapitre4/qcm", help="Sous-chemin filtre (mettre '' pour tout www)")
    parser.add_argument("--no-force", action="store_true", help="Ne pas écraser les images > 1.5 Ko déjà présentes")
    parser.add_argument("--no-zip", action="store_true", help="Ne pas créer les archives *_corrige.zip")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve()
    www_dir = (repo_root / args.www).resolve()
    pool_index = build_pool_index(repo_root, www_dir)

    modules = discover_qcm_modules(www_dir, filter_subpath=args.filter)
    if not modules:
        print("Aucun module QCM trouvé avec le filtre :", args.filter)
        return

    print(f"Modules QCM détectés ({len(modules)}) :")
    for m in modules:
        print("  -", m.relative_to(www_dir))
    print("-" * 60)

    all_reports = []
    for mod in modules:
        rep = process_one_module(
            repo_root=repo_root,
            module_dir=mod,
            pool_index=pool_index,
            force_images=not args.no_force,
            make_zip=not args.no_zip,
        )
        all_reports.append(rep)

    global_report = www_dir / "rapport_global_tous_qcm.json"
    global_report.write_text(json.dumps(all_reports, indent=2, ensure_ascii=False), encoding="utf-8")
    print("-" * 60)
    print(f"Terminé ! Rapport global enregistré : {global_report}")


if __name__ == "__main__":
    main()