import os
import re
import stat
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent


def trouver_racine_projet() -> Path:
    for candidat in [BASE_DIR, BASE_DIR.parent]:
        if (candidat / "page5dc2.js").exists() or (candidat / "qcm3.html").exists():
            return candidat
    for f in BASE_DIR.rglob("page5dc2.js"):
        return f.parent
    return BASE_DIR


PROJECT_DIR = trouver_racine_projet()
IMAGES_DIR = PROJECT_DIR / "images"


def nettoyer_nom_fichier(nom: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", nom).strip().strip(".")


def get_font(size: int = 16):
    for name in ["arial.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf", "segoeui.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


def enregistrer_image(img: Image.Image, cible: Path) -> None:
    cible.parent.mkdir(parents=True, exist_ok=True)
    suffix = cible.suffix.lower()

    if suffix in (".jpg", ".jpeg"):
        if img.mode != "RGB":
            img = img.convert("RGB")
        save_kwargs = {"format": "JPEG", "quality": 95, "optimize": True}
    elif suffix == ".gif":
        if img.mode not in ("P", "RGB"):
            img = img.convert("RGB")
        save_kwargs = {"format": "GIF"}
    else:
        save_kwargs = {"format": "PNG"}

    if cible.exists():
        try:
            os.chmod(cible, stat.S_IWRITE | stat.S_IREAD)
        except Exception:
            pass

    fd, tmp_name = tempfile.mkstemp(suffix=suffix, dir=str(cible.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)

    try:
        img.save(tmp_path, **save_kwargs)
        os.replace(tmp_path, cible)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass
        img.save(cible, **save_kwargs)


def extraire_dimensions_images(racine: Path) -> dict[str, tuple[int, int]]:
    tailles = {}
    for js_file in racine.rglob("page*.js"):
        txt = js_file.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"<bloc>(.*?)</bloc>", txt, flags=re.DOTALL):
            bloc = m.group(1)
            src_m = re.search(r"<src>(.*?)</src>", bloc)
            w_m = re.search(r"<w>(\d+)</w>", bloc)
            h_m = re.search(r"<h>(\d+)</h>", bloc)
            if src_m and w_m and h_m:
                nom = nettoyer_nom_fichier(src_m.group(1).replace("images/", ""))
                if nom:
                    tailles[nom] = (max(64, int(w_m.group(1)) * 2), max(48, int(h_m.group(1)) * 2))
    return tailles


def dessiner_visuel_specifique(nom: str, w: int, h: int) -> Image.Image:
    suffix = Path(nom).suffix.lower()
    mode = "RGB" if suffix in (".jpg", ".jpeg", ".gif") else "RGBA"
    bg = "#FFFFFF" if mode == "RGB" else (255, 255, 255, 255)
    img = Image.new(mode, (w, h), bg)
    d = ImageDraw.Draw(img)

    f_titre = get_font(max(13, min(24, h // 7)))
    f_texte = get_font(max(11, min(18, h // 10)))
    f_petit = get_font(max(10, min(14, h // 13)))

    d.rectangle([2, 2, w - 3, h - 3], outline="#2563EB", width=2)

    if nom == "imgdgrvzo923276.png":
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=12, fill="#EFF6FF", outline="#1D4ED8", width=2)
        d.text((22, h // 2 - 10), "WORD 2016", fill="#1E3A8A", font=f_titre)
        return img

    if nom == "imgzlzebk8703.png":
        d.rounded_rectangle([18, 18, w - 18, h - 18], radius=14, fill="#F8FAFC", outline="#3B82F6", width=2)
        d.ellipse([42, 55, 132, 145], fill="#FDE68A", outline="#D97706", width=2)
        d.text((52, 152), "Formes", fill="#0F172A", font=f_texte)
        d.rounded_rectangle([185, 55, 315, 100], radius=6, fill="#DBEAFE", outline="#1D4ED8", width=2)
        d.rounded_rectangle([185, 118, 242, 154], radius=6, fill="#E0E7FF", outline="#4338CA", width=2)
        d.rounded_rectangle([258, 118, 315, 154], radius=6, fill="#DCFCE7", outline="#15803D", width=2)
        d.text((195, 162), "SmartArt", fill="#0F172A", font=f_texte)
        d.text((356, 72), "WordArt", fill="#93C5FD", font=get_font(34))
        d.text((352, 68), "WordArt", fill="#DC2626", font=get_font(34))
        d.text((365, 162), "WordArt", fill="#0F172A", font=f_texte)
        return img

    if nom == "imgfpqvhv24175.png":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=10, fill="#FEF3C7", outline="#D97706", width=2)
        d.polygon([(w // 2, 26), (w - 24, h - 38), (24, h - 38)], fill="#F59E0B", outline="#92400E", width=2)
        d.text((18, h - 26), "Objets", fill="#1E293B", font=f_texte)
        return img

    if nom == "imgargneh678332.png":
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=12, fill="#ECFDF5", outline="#059669", width=2)
        d.rectangle([34, 34, w - 34, h - 42], fill="#D1FAE5", outline="#047857", width=2)
        d.text((28, h - 30), "Mise en forme", fill="#064E3B", font=f_texte)
        return img

    if nom == "imgnbtbdf434475.png":
        d.rectangle([10, 10, w - 10, 44], fill="#DBEAFE", outline="#1D4ED8", width=2)
        d.rectangle([16, 12, 130, 42], fill="#1D4ED8")
        d.text((24, 18), "Insertion", fill="#FFFFFF", font=f_texte)
        d.text((146, 18), "Accueil   Creation", fill="#475569", font=f_petit)
        d.rounded_rectangle([24, 62, w - 24, h - 16], radius=8, fill="#F8FAFC", outline="#64748B", width=2)
        d.rectangle([42, 78, 138, h - 30], fill="#BFDBFE", outline="#2563EB", width=2)
        d.polygon([(52, h - 36), (78, 102), (102, 122), (128, h - 36)], fill="#1D4ED8")
        d.text((156, 88), "Onglet Insertion", fill="#0F172A", font=f_titre)
        d.text((156, 124), "-> Illustrations -> Image", fill="#1D4ED8", font=f_texte)
        return img

    if nom == "imgbncrjh542931.png":
        pad = 14
        ew = (w - pad * 4) // 3
        d.ellipse([pad, 18, pad + ew, h - 26], fill="#FDE68A", outline="#D97706", width=3)
        d.rectangle([pad * 2 + ew, 20, pad * 2 + ew * 2, h - 26], fill="#BFDBFE", outline="#2563EB", width=3)
        x3 = pad * 3 + ew * 2
        d.polygon([(x3 + ew // 2, 18), (x3 + ew, h - 26), (x3, h - 26)], fill="#BBF7D0", outline="#15803D", width=3)
        d.text((14, h - 20), "Formes geometriques", fill="#0F172A", font=f_petit)
        return img

    if nom == "imgvoisnj575385.png":
        bw = max(68, w // 4)
        bh = max(32, h // 6)
        tx = w // 2 - bw // 2
        ty = 16
        d.rounded_rectangle([tx, ty, tx + bw, ty + bh], radius=6, fill="#DBEAFE", outline="#1D4ED8", width=3)
        d.text((tx + 10, ty + 8), "SmartArt", fill="#1E3A8A", font=f_texte)
        my = ty + bh + 18
        lx = w // 4 - bw // 2
        rx = (3 * w) // 4 - bw // 2
        by = my + 16
        d.line([(w // 2, ty + bh), (w // 2, my)], fill="#1D4ED8", width=3)
        d.line([(lx + bw // 2, my), (rx + bw // 2, my)], fill="#1D4ED8", width=3)
        d.line([(lx + bw // 2, my), (lx + bw // 2, by)], fill="#1D4ED8", width=3)
        d.line([(rx + bw // 2, my), (rx + bw // 2, by)], fill="#1D4ED8", width=3)
        d.rounded_rectangle([lx, by, lx + bw, by + bh], radius=6, fill="#E0E7FF", outline="#4338CA", width=2)
        d.text((lx + 12, by + 8), "Bloc 1", fill="#312E81", font=f_petit)
        d.rounded_rectangle([rx, by, rx + bw, by + bh], radius=6, fill="#DCFCE7", outline="#15803D", width=2)
        d.text((rx + 12, by + 8), "Bloc 2", fill="#14532D", font=f_petit)
        d.text((14, h - 20), "Diagramme SmartArt", fill="#0F172A", font=f_petit)
        return img

    if nom == "imgutepbe747382.png":
        d.rounded_rectangle([10, 10, w - 10, h - 24], radius=8, fill="#FFFBEB", outline="#F59E0B", width=2)
        f_wa = get_font(max(22, min(42, h // 3)))
        d.text((28, 18), "WordArt", fill="#FDBA74", font=f_wa)
        d.text((24, 14), "WordArt", fill="#B91C1C", font=f_wa)
        d.text((14, h - 20), "Effet texte WordArt", fill="#0F172A", font=f_petit)
        return img

    if nom == "imgtngtfl935622.png":
        rx1, ry1 = int(w * 0.24), int(h * 0.24)
        rx2, ry2 = int(w * 0.76), int(h * 0.76)
        d.rectangle([rx1, ry1, rx2, ry2], fill="#EFF6FF", outline="#1D4ED8", width=3)
        d.polygon([(rx1 + 18, ry1 + 22), (rx2 - 18, (ry1 + ry2) // 2), (rx1 + 18, ry2 - 22)], fill="#93C5FD", outline="#1E40AF", width=2)
        mid_y = (ry1 + ry2) // 2
        d.rectangle([rx1 - 7, mid_y - 7, rx1 + 7, mid_y + 7], fill="#FFFFFF", outline="#DC2626", width=3)
        d.text((max(8, rx1 - 65), mid_y - 28), "Poignee 1", fill="#DC2626", font=f_petit)
        d.line([(rx1 + 12, mid_y), (rx1 + 46, mid_y)], fill="#DC2626", width=4)
        d.polygon([(rx1 + 52, mid_y), (rx1 + 42, mid_y - 6), (rx1 + 42, mid_y + 6)], fill="#DC2626")
        d.rectangle([rx2 - 7, mid_y - 7, rx2 + 7, mid_y + 7], fill="#FFFFFF", outline="#DC2626", width=3)
        d.text((min(w - 75, rx2 + 12), mid_y - 28), "Poignee 2", fill="#DC2626", font=f_petit)
        d.line([(rx2 - 12, mid_y), (rx2 - 46, mid_y)], fill="#DC2626", width=4)
        d.polygon([(rx2 - 52, mid_y), (rx2 - 42, mid_y - 6), (rx2 - 42, mid_y + 6)], fill="#DC2626")
        d.text((14, h - 22), "Taille horizontale : poignees laterales", fill="#0F172A", font=f_petit)
        return img

    if nom == "imgehlthg318524.png":
        bw = max(72, w // 6)
        bh = max(34, h // 4)
        ax = w // 2 - bw // 2
        ay = 16
        d.rounded_rectangle([ax, ay, ax + bw, ay + bh], radius=6, fill="#DBEAFE", outline="#1D4ED8", width=3)
        d.text((ax + bw // 2 - 8, ay + 8), "A", fill="#1E3A8A", font=f_titre)
        by = ay + bh + 26
        spacing = max(bw + 16, (w - 40) // 3)
        start_x = max(14, (w - (spacing * 2 + bw)) // 2)
        bx = start_x
        cx = start_x + spacing
        dx = start_x + spacing * 2
        d.line([(w // 2, ay + bh), (w // 2, ay + bh + 13)], fill="#1D4ED8", width=3)
        d.line([(bx + bw // 2, ay + bh + 13), (dx + bw // 2, ay + bh + 13)], fill="#1D4ED8", width=3)
        for px in (bx + bw // 2, cx + bw // 2, dx + bw // 2):
            d.line([(px, ay + bh + 13), (px, by)], fill="#1D4ED8", width=3)
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill="#E0E7FF", outline="#4338CA", width=2)
        d.text((bx + bw // 2 - 8, by + 8), "B", fill="#312E81", font=f_titre)
        d.rounded_rectangle([cx, by, cx + bw, by + bh], radius=6, fill="#DCFCE7", outline="#15803D", width=2)
        d.text((cx + bw // 2 - 8, by + 8), "C", fill="#14532D", font=f_titre)
        d.rectangle([dx, by, dx + bw, by + bh], outline="#DC2626", width=3)
        d.text((dx + bw // 2 - 14, by + 8), "+ D", fill="#DC2626", font=f_titre)
        d.text((14, h - 22), "SmartArt : C -> Creation -> Ajouter une forme", fill="#0F172A", font=f_petit)
        return img

    if nom in ("imgdbnvkn13789.png", "im.jpg"):
        mid_x = w // 2
        d.rounded_rectangle([20, 24, mid_x - 36, h - 28], radius=8, fill="#F1F5F9", outline="#64748B", width=2)
        d.text((34, 34), "Style 1", fill="#475569", font=f_titre)
        d.ellipse([42, 66, 92, 116], fill="#CBD5E1", outline="#475569", width=2)
        d.rectangle([108, 70, 162, 114], fill="#E2E8F0", outline="#475569", width=2)
        d.line([(mid_x - 24, h // 2), (mid_x + 24, h // 2)], fill="#DC2626", width=5)
        d.polygon([(mid_x + 32, h // 2), (mid_x + 18, h // 2 - 9), (mid_x + 18, h // 2 + 9)], fill="#DC2626")
        d.rounded_rectangle([mid_x + 36, 24, w - 20, h - 28], radius=8, fill="#EFF6FF", outline="#1D4ED8", width=3)
        d.text((mid_x + 50, 34), "Style 2 (Format)", fill="#1D4ED8", font=f_titre)
        d.ellipse([mid_x + 58, 66, mid_x + 108, 116], fill="#F59E0B", outline="#92400E", width=3)
        d.rectangle([mid_x + 124, 70, mid_x + 178, 114], fill="#2563EB", outline="#1E3A8A", width=3)
        return img

    if nom in ("imgzorbfa937852.png", "imgmejmkq740866.png", "imghmddvq871934.png"):
        palettes = {
            "imgzorbfa937852.png": ("#DBEAFE", "#1D4ED8", "S1"),
            "imgmejmkq740866.png": ("#FEF3C7", "#D97706", "S2"),
            "imghmddvq871934.png": ("#DCFCE7", "#15803D", "S3"),
        }
        fill_c, out_c, lbl = palettes[nom]
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=6, fill=fill_c, outline=out_c, width=2)
        d.ellipse([12, 14, 38, h - 14], fill="#FFFFFF", outline=out_c, width=2)
        d.rectangle([46, 16, 74, h - 16], fill=out_c)
        d.text((w - 36, h // 2 - 8), lbl, fill="#0F172A", font=f_petit)
        return img

    if nom == "modifier.jpg":
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=8, fill="#EFF6FF", outline="#1D4ED8", width=2)
        d.rectangle([16, 18, 66, h - 18], fill="#93C5FD", outline="#1E40AF", width=2)
        d.line([(76, h // 2), (112, h // 2)], fill="#DC2626", width=3)
        d.polygon([(118, h // 2), (108, h // 2 - 6), (108, h // 2 + 6)], fill="#DC2626")
        d.ellipse([126, 18, 176, h - 18], fill="#FDE68A", outline="#D97706", width=2)
        d.text((186, h // 2 - 9), "Modifier la forme", fill="#0F172A", font=f_texte)
        return img

    if nom in ("stzle1.jpg", "stzle2.jpg", "stzle3.jpg"):
        styles = {
            "stzle1.jpg": ("#EFF6FF", "#1D4ED8", "#93C5FD", "Ombre"),
            "stzle2.jpg": ("#FDF2F8", "#BE185D", "#F9A8D4", "Contour"),
            "stzle3.jpg": ("#ECFDF5", "#047857", "#6EE7B7", "Effet"),
        }
        bg_c, fg_c, sh_c, tag = styles[nom]
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=6, fill=bg_c, outline=fg_c, width=2)
        d.text((16, 12), "Aa", fill=sh_c, font=f_titre)
        d.text((13, 9), "Aa", fill=fg_c, font=f_titre)
        d.text((54, h // 2 - 7), tag, fill="#0F172A", font=f_petit)
        return img

    d.text((14, h // 2 - 8), Path(nom).stem, fill="#0F172A", font=f_texte)
    return img


def generer_assets_fx(racine: Path) -> int:
    count = 0
    fx_qcm = racine / "fx" / "qcm"
    fx_time = racine / "fx" / "time"

    for idx, coche in [(0, False), (1, True)]:
        im = Image.new("RGBA", (32, 32), (255, 255, 255, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([3, 3, 29, 29], fill=(255, 255, 255, 255), outline=(29, 78, 216, 255), width=2)
        if coche:
            d.ellipse([9, 9, 23, 23], fill=(29, 78, 216, 255))
        enregistrer_image(im, fx_qcm / f"ccircle{idx}.png")
        count += 1

        im_sq = Image.new("RGBA", (32, 32), (255, 255, 255, 0))
        ds = ImageDraw.Draw(im_sq)
        ds.rectangle([4, 4, 28, 28], fill=(255, 255, 255, 255), outline=(29, 78, 216, 255), width=2)
        if coche:
            ds.line([(9, 16), (14, 21), (23, 11)], fill=(22, 163, 74, 255), width=3)
        enregistrer_image(im_sq, fx_qcm / f"carre{idx}.png")
        count += 1

    im_arr = Image.new("RGBA", (40, 40), (255, 255, 255, 0))
    da = ImageDraw.Draw(im_arr)
    da.polygon([(10, 8), (30, 20), (10, 32)], fill=(29, 78, 216, 255))
    enregistrer_image(im_arr, fx_qcm / "mat-right.png")
    count += 1

    total_steps = 25
    for step in range(total_steps):
        im_t = Image.new("RGBA", (48, 48), (255, 255, 255, 0))
        dt = ImageDraw.Draw(im_t)
        dt.ellipse([4, 4, 44, 44], fill=(239, 246, 255, 255), outline=(29, 78, 216, 255), width=3)
        angle = -90 + int((step / total_steps) * 360)
        dt.pieslice([8, 8, 40, 40], start=-90, end=angle, fill=(59, 130, 246, 255))
        enregistrer_image(im_t, fx_time / f"timeb{step}.png")
        count += 1

    return count


def main() -> None:
    tailles = extraire_dimensions_images(PROJECT_DIR)

    toutes_images = set(tailles.keys())
    toutes_images.update([
        "fond-white.png",
        "imgdgrvzo923276.png",
        "imgzlzebk8703.png",
        "imgfpqvhv24175.png",
        "imgargneh678332.png",
        "imgnbtbdf434475.png",
        "imgbncrjh542931.png",
        "imgutepbe747382.png",
        "imgvoisnj575385.png",
        "imgtngtfl935622.png",
        "imgdnrlbz822442.png",
        "imgehlthg318524.png",
        "imgdbnvkn13789.png",
        "imgzorbfa937852.png",
        "imgmejmkq740866.png",
        "imghmddvq871934.png",
        "modifier.jpg",
        "stzle1.jpg",
        "stzle2.jpg",
        "stzle3.jpg",
        "im.jpg",
        "bilan.png",
    ])

    ok = 0
    for nom in sorted(toutes_images):
        if "fond-white" in nom.lower():
            enregistrer_image(Image.new("RGB", (960, 720), "#FFFFFF"), IMAGES_DIR / nom)
            ok += 1
            continue
        w, h = tailles.get(nom, (420, 180))
        visuel = dessiner_visuel_specifique(nom, w, h)
        enregistrer_image(visuel, IMAGES_DIR / nom)
        ok += 1

    fx_ok = generer_assets_fx(PROJECT_DIR)
    print(f"Genere {ok} images dans {IMAGES_DIR} et {fx_ok} fichiers dans fx/")


if __name__ == "__main__":
    main()