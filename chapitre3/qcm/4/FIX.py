import os
import re
import stat
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent


def trouver_racine_projet() -> Path:
    for candidat in [BASE_DIR, BASE_DIR.parent]:
        if (candidat / "qcm4.html").exists() or (candidat / "javascript" / "pagecb17.js").exists():
            return candidat
    for f in BASE_DIR.rglob("qcm4.html"):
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


def extraire_images_cb17(racine: Path) -> dict[str, tuple[int, int]]:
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
                    tailles[nom] = (max(80, int(w_m.group(1)) * 2), max(60, int(h_m.group(1)) * 2))
    return tailles


def dessiner_visuel_pagecb17(nom: str, w: int, h: int) -> Image.Image:
    nom_low = nom.lower()
    if "fond-white" in nom_low:
        return Image.new("RGB", (960, 720), "#FFFFFF")

    suffix = Path(nom).suffix.lower()
    mode = "RGB" if suffix in (".jpg", ".jpeg", ".gif") else "RGBA"
    bg = "#FFFFFF" if mode == "RGB" else (255, 255, 255, 255)
    img = Image.new(mode, (w, h), bg)
    d = ImageDraw.Draw(img)

    f_titre = get_font(max(14, min(26, h // 5)))
    f_texte = get_font(max(12, min(20, h // 7)))
    f_petit = get_font(max(11, min(15, h // 10)))

    d.rectangle([2, 2, w - 3, h - 3], outline="#1D4ED8", width=2)

    # Bouton de navigation mat-right.png
    if nom == "mat-right.png":
        im_btn = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
        db = ImageDraw.Draw(im_btn)
        db.ellipse([4, 4, 60, 60], fill="#0284C7", outline="#0369A1", width=3)
        db.polygon([(22, 18), (46, 32), (22, 46)], fill="#FFFFFF")
        return im_btn

    # 1. Liste a puces (imgvszeww9739.png)
    if nom == "imgvszeww9739.png":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#EFF6FF", outline="#2563EB", width=2)
        for y_pos in [48, 98, 148]:
            d.ellipse([26, y_pos - 5, 38, y_pos + 7], fill="#1D4ED8")
            d.rounded_rectangle([54, y_pos - 4, w - 32, y_pos + 6], radius=3, fill="#334155")

    # 2. Liste numerotee (imgaqzsuh15224.png)
    elif nom == "imgaqzsuh15224.png":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#ECFDF5", outline="#059669", width=2)
        for idx, y_pos in enumerate([48, 98, 148], start=1):
            d.text((22, y_pos - 10), f"{idx}.", fill="#047857", font=f_texte)
            d.rounded_rectangle([58, y_pos - 4, w - 32, y_pos + 6], radius=3, fill="#1E293B")

    # 3. Touche Entree pour continuer la liste numerotee (entr.jpg)
    elif nom == "entr.jpg":
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=10, fill="#FFFBEB", outline="#D97706", width=2)
        d.text((24, 34), "1.", fill="#B45309", font=f_texte)
        d.rounded_rectangle([56, 40, w // 2 + 40, 50], radius=2, fill="#475569")
        d.text((24, 76), "2.", fill="#B45309", font=f_texte)
        d.rounded_rectangle([56, 82, w // 2 + 10, 92], radius=2, fill="#94A3B8")
        kx1, ky1, kx2, ky2 = w - 175, 32, w - 28, h - 32
        d.rounded_rectangle([kx1, ky1, kx2, ky2], radius=8, fill="#FDE68A", outline="#92400E", width=3)
        d.line([(kx1 + 24, (ky1 + ky2) // 2), (kx2 - 24, (ky1 + ky2) // 2)], fill="#78350F", width=4)
        d.line([(kx1 + 24, (ky1 + ky2) // 2), (kx1 + 24, (ky1 + ky2) // 2 - 22)], fill="#78350F", width=4)
        d.polygon([(kx1 + 14, (ky1 + ky2) // 2), (kx1 + 28, (ky1 + ky2) // 2 - 8), (kx1 + 28, (ky1 + ky2) // 2 + 8)], fill="#78350F")

    # 4. Inserer une equation (equat.jpg)
    elif nom == "equat.jpg":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F5F3FF", outline="#7C3AED", width=2)
        f_eq = get_font(max(22, min(42, h // 3)))
        d.text((26, h // 2 - 24), "π  |  x² + y² = z²  |  ∑", fill="#4C1D95", font=f_eq)

    # 5. Inserer un symbole (sz11.jpg) -> vrais symboles visuels
    elif nom == "sz11.jpg":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#FEF2F2", outline="#DC2626", width=2)
        f_sym = get_font(max(24, min(46, h // 3)))
        d.text((26, h // 2 - 26), "Ω    α    β    ©    §", fill="#991B1B", font=f_sym)

    # 6. Vignettes d'icones (sz3.jpg, sz4.jpg, sz8.jpg, sz1.jpg)
    elif nom in ("sz3.jpg", "sz4.jpg", "sz8.jpg", "sz1.jpg"):
        if nom == "sz3.jpg":
            d.ellipse([14, h // 2 - 5, 22, h // 2 + 3], fill="#1D4ED8")
            d.line([(30, h // 2 - 1), (w - 14, h // 2 - 1)], fill="#1E293B", width=3)
        elif nom == "sz4.jpg":
            d.text((10, h // 2 - 10), "1.", fill="#047857", font=f_petit)
            d.line([(32, h // 2 - 1), (w - 14, h // 2 - 1)], fill="#1E293B", width=3)
        elif nom == "sz8.jpg":
            d.text((max(10, w // 2 - 12), max(6, h // 2 - 14)), "π", fill="#6D28D9", font=f_texte)
        elif nom == "sz1.jpg":
            d.text((max(10, w // 2 - 12), max(6, h // 2 - 14)), "Ω", fill="#B91C1C", font=f_texte)

    # 7. Bilan et page d'accueil
    elif nom == "bilan.png":
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F8FAFC", outline="#475569", width=2)
        d.text((18, h // 2 - 12), "Bilan / Résultat", fill="#0F172A", font=f_texte)

    else:
        # Apercu de mise en page (lettrine + lignes de texte)
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F8FAFC", outline="#3B82F6", width=2)
        d.rectangle([18, 18, 62, 62], fill="#DBEAFE", outline="#1D4ED8", width=2)
        d.text((28, 24), "L", fill="#1E3A8A", font=f_titre)
        for ly in [24, 42, 60, 78]:
            sx = 72 if ly < 68 else 20
            d.line([(sx, ly), (w - 20, ly)], fill="#64748B", width=3)

    return img


def main() -> None:
    tailles = extraire_images_cb17(PROJECT_DIR)
    images_cb17 = {
        "fond-white.png",
        "imgdgrvzo923276.png",
        "imgzlzebk8703.png",
        "imgfpqvhv24175.png",
        "imgargneh678332.png",
        "imgvszeww9739.png",
        "imgaqzsuh15224.png",
        "entr.jpg",
        "equat.jpg",
        "sz3.jpg",
        "sz4.jpg",
        "sz8.jpg",
        "sz11.jpg",
        "sz1.jpg",
        "bilan.png",
        "mat-right.png",
    }
    images_cb17.update(tailles.keys())

    ok = 0
    for nom in sorted(images_cb17):
        w, h = tailles.get(nom, (440, 200))
        visuel = dessiner_visuel_pagecb17(nom, w, h)
        enregistrer_image(visuel, IMAGES_DIR / nom)
        if nom == "mat-right.png":
            enregistrer_image(visuel, PROJECT_DIR / "fx" / "qcm" / "mat-right.png")
        ok += 1

    print(f"تم توليد {ok} صورة في {IMAGES_DIR} (بما فيها mat-right.png)")


if __name__ == "__main__":
    main()