import html
import os
import re
import stat
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent


def trouver_racine_projet() -> Path:
    if (BASE_DIR / "images").exists() or list(BASE_DIR.glob("*.html")) or list(BASE_DIR.rglob("page*.js")):
        return BASE_DIR
    cible = BASE_DIR / "chapitre3" / "qcm" / "6"
    if cible.exists():
        return cible
    return BASE_DIR


PROJECT_DIR = trouver_racine_projet()


def nettoyer_nom(nom: str) -> str:
    nom = html.unescape(nom).strip().lstrip("/")
    return re.sub(r'[<>:"|?*\x00-\x1f]', "", nom)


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
        kwargs = {"format": "JPEG", "quality": 95, "optimize": True}
    elif suffix == ".gif":
        if img.mode not in ("P", "RGB"):
            img = img.convert("RGB")
        kwargs = {"format": "GIF"}
    else:
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        kwargs = {"format": "PNG"}

    if cible.exists():
        try:
            os.chmod(cible, stat.S_IWRITE | stat.S_IREAD)
        except Exception:
            pass

    fd, tmp_name = tempfile.mkstemp(suffix=suffix, dir=str(cible.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)

    try:
        img.save(tmp_path, **kwargs)
        os.replace(tmp_path, cible)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass
        img.save(cible, **kwargs)


def nettoyer_html_texte(raw: str) -> str:
    txt = html.unescape(raw)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def analyser_pages_et_images(racine: Path) -> dict[str, dict]:
    """Extracts the question text, choices, and exact dimensions for every image in page*.js."""
    mapping: dict[str, dict] = {}

    for js_file in racine.rglob("page*.js"):
        txt = js_file.read_text(encoding="utf-8", errors="ignore")
        for poff_m in re.finditer(r"poff\[(\d+)\]\s*=\s*\"(.*?)\"\s*;", txt, flags=re.DOTALL):
            page_num = int(poff_m.group(1))
            xml_raw = poff_m.group(2).replace('\\"', '"').replace("\\/", "/")
            blocs = re.findall(r"<bloc>(.*?)</bloc>", xml_raw, flags=re.DOTALL)

            textes_page = []
            reponses_page = []

            for b in blocs:
                t_m = re.search(r"<type>(.*?)</type>", b)
                btype = t_m.group(1).strip() if t_m else ""

                for tag in ("text", "contenu3"):
                    m_tag = re.search(rf"<{tag}><!\[CDATA\[(.*?)\]\]></{tag}>|<{tag}>(.*?)</{tag}>", b, flags=re.DOTALL)
                    if m_tag:
                        clean = nettoyer_html_texte(m_tag.group(1) or m_tag.group(2) or "")
                        if not clean or re.match(r"^\d+/\d+:?$", clean) or clean == "QCM" or "lycée" in clean.lower():
                            continue
                        if btype == "qcm" and tag == "text":
                            reponses_page.append(clean.replace("*", ""))
                        else:
                            textes_page.append(clean)

            contexte_complet = (" ".join(textes_page) + " " + " ".join(reponses_page)).lower()

            for b in blocs:
                t_m = re.search(r"<type>(.*?)</type>", b)
                btype = t_m.group(1).strip() if t_m else ""
                if btype == "img":
                    s_m = re.search(r"<src>(.*?)</src>", b)
                    w_m = re.search(r"<w>(\d+)</w>", b)
                    h_m = re.search(r"<h>(\d+)</h>", b)
                    if s_m:
                        rel = nettoyer_nom(s_m.group(1))
                        if not rel.startswith(("images/", "fx/")):
                            rel = f"images/{rel}"
                        w = max(100, int(w_m.group(1)) * 2) if w_m else 360
                        h = max(80, int(h_m.group(1)) * 2) if h_m else 200
                        mapping[rel] = {
                            "page": page_num,
                            "contexte": contexte_complet,
                            "titre": textes_page[0] if textes_page else "",
                            "w": w,
                            "h": h,
                        }

    return mapping


def dessiner_visuel_adapte(rel_path: str, info: dict) -> Image.Image:
    nom = Path(rel_path).name.lower()
    suffix = Path(rel_path).suffix.lower()
    w, h = info["w"], info["h"]
    ctx = info["contexte"]

    if "fond-white" in nom:
        return Image.new("RGB", (960, 720), "#FFFFFF")

    mode = "RGB" if suffix in (".jpg", ".jpeg", ".gif") else "RGBA"
    bg = "#FFFFFF" if mode == "RGB" else (255, 255, 255, 255)
    img = Image.new(mode, (w, h), bg)
    d = ImageDraw.Draw(img)

    f_big = get_font(max(18, min(38, h // 4)))
    f_med = get_font(max(13, min(22, h // 7)))
    f_sm = get_font(max(11, min(15, h // 10)))

    d.rectangle([2, 2, w - 3, h - 3], outline="#1D4ED8", width=2)

    # 1. Caution / Attention
    if "caution" in nom:
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=8, fill="#FEF3C7", outline="#D97706", width=2)
        d.polygon([(w // 2, 12), (w - 14, h - 14), (14, h - 14)], fill="#FDE68A", outline="#B45309")
        d.text((w // 2 - 4, h // 2 - 6), "!", fill="#92400E", font=f_big)
        return img

    # 2. Bilan
    if "bilan" in nom:
        d.rounded_rectangle([8, 8, w - 8, h - 8], radius=8, fill="#EFF6FF", outline="#2563EB", width=2)
        d.text((18, h // 2 - 12), "Bilan / Score", fill="#1E3A8A", font=f_med)
        return img

    # 3. Images d'accueil (page 0)
    if info["page"] == 0:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=10, fill="#F8FAFC", outline="#3B82F6", width=2)
        if w > h * 1.1:
            # Feuille Word centrale avec en-tête, colonnes et pied de page
            d.rectangle([24, 20, w - 24, 42], fill="#DBEAFE", outline="#2563EB", width=1)
            d.text((34, 24), "Mise en page - Word 2016", fill="#1E3A8A", font=f_sm)
            mid = w // 2
            for y_l in range(58, h - 42, 16):
                d.line([(28, y_l), (mid - 12, y_l)], fill="#475569", width=3)
                d.line([(mid + 12, y_l), (w - 28, y_l)], fill="#475569", width=3)
            d.rectangle([24, h - 34, w - 24, h - 16], fill="#E2E8F0", outline="#64748B", width=1)
        else:
            # Vignette page encadrée
            d.rectangle([18, 18, w - 18, h - 18], fill="#EFF6FF", outline="#1D4ED8", width=3)
            d.text((26, h // 2 - 10), "Word 2016", fill="#1E40AF", font=f_sm)
        return img

    # 4. Détection thématique selon la question
    if "marge" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F8FAFC", outline="#0284C7", width=2)
        m = max(28, min(w, h) // 4)
        d.rectangle([m, m, w - m, h - m], fill="#EFF6FF", outline="#2563EB", width=2)
        d.line([(12, h // 2), (m, h // 2)], fill="#DC2626", width=3)
        d.line([(w - m, h // 2), (w - 12, h // 2)], fill="#DC2626", width=3)
        d.text((m + 10, h // 2 - 10), "Marges de page", fill="#1E3A8A", font=f_sm)

    elif "orientation" in ctx or "portrait" in ctx or "paysage" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#FFFBEB", outline="#D97706", width=2)
        d.rectangle([26, 24, 92, h - 24], fill="#FFFFFF", outline="#1D4ED8", width=3)
        d.text((32, h // 2 - 8), "Portrait", fill="#1E3A8A", font=f_sm)
        pw = min(145, w // 2 - 20)
        ph = max(56, h // 2)
        py = (h - ph) // 2
        d.rectangle([w - pw - 24, py, w - 24, py + ph], fill="#FFFFFF", outline="#059669", width=3)
        d.text((w - pw - 12, py + ph // 2 - 8), "Paysage", fill="#065F46", font=f_sm)

    elif "colonne" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F8FAFC", outline="#0284C7", width=2)
        nb_c = 3 if "trois" in ctx or "3" in ctx else 2
        esp = 14
        cw = max(36, (w - 40 - (nb_c - 1) * esp) // nb_c)
        for i in range(nb_c):
            x1 = 20 + i * (cw + esp)
            d.rectangle([x1, 22, x1 + cw, h - 22], fill="#FFFFFF", outline="#94A3B8", width=2)
            for yl in range(34, h - 28, 14):
                d.line([(x1 + 8, yl), (x1 + cw - 8, yl)], fill="#334155", width=2)

    elif "lettrine" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#EFF6FF", outline="#2563EB", width=2)
        box = min(76, h - 36)
        d.rectangle([22, 20, 22 + box, 20 + box], fill="#DBEAFE", outline="#1D4ED8", width=3)
        d.text((34, 24), "L", fill="#1E3A8A", font=f_big)
        for idx, yl in enumerate(range(26, h - 20, 16)):
            sx = 32 + box if yl < 24 + box else 22
            d.line([(sx, yl), (w - 22, yl)], fill="#334155", width=3)

    elif "bordure" in ctx or "encadrement" in ctx:
        d.rectangle([16, 16, w - 16, h - 16], outline="#DC2626", width=4)
        d.rectangle([24, 24, w - 24, h - 24], outline="#2563EB", width=2)
        for yl in range(44, h - 34, 18):
            d.line([(40, yl), (w - 40, yl)], fill="#475569", width=3)

    elif "filigrane" in ctx or "filigranne" in ctx:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F8FAFC", outline="#64748B", width=2)
        d.text((w // 5, h // 2 - 16), "CONFIDENTIEL", fill="#CBD5E1", font=f_big)
        for yl in range(32, h - 28, 22):
            d.line([(28, yl), (w - 28, yl)], fill="#334155", width=2)

    elif "en-tête" in ctx or "entête" in ctx or "pied de page" in ctx or "numéro de page" in ctx:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#FFFFFF", outline="#2563EB", width=2)
        d.rectangle([20, 20, w - 20, 46], fill="#DBEAFE", outline="#1D4ED8", width=2)
        d.text((30, 25), "En-tete de page", fill="#1E3A8A", font=f_sm)
        for yl in range(62, h - 54, 16):
            d.line([(26, yl), (w - 26, yl)], fill="#94A3B8", width=2)
        d.rectangle([20, h - 46, w - 20, h - 20], fill="#FEF3C7", outline="#D97706", width=2)
        d.text((30, h - 41), "Pied de page  |  Page 1", fill="#92400E", font=f_sm)

    elif "puce" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#EFF6FF", outline="#2563EB", width=2)
        for idx in range(3):
            yp = 34 + idx * max(28, (h - 50) // 3)
            d.ellipse([26, yp - 5, 38, yp + 7], fill="#1D4ED8")
            d.rounded_rectangle([52, yp - 4, w - 28, yp + 6], radius=3, fill="#334155")

    elif "numérotée" in ctx or "numerotee" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#ECFDF5", outline="#059669", width=2)
        for idx in range(1, 4):
            yp = 34 + (idx - 1) * max(28, (h - 50) // 3)
            d.text((22, yp - 10), f"{idx}.", fill="#047857", font=f_med)
            d.rounded_rectangle([56, yp - 4, w - 28, yp + 6], radius=3, fill="#1E293B")

    elif "équation" in ctx or "equation" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#F5F3FF", outline="#7C3AED", width=2)
        d.text((26, h // 2 - 20), "π   |   x² + y² = z²   |   ∑", fill="#4C1D95", font=f_big)

    elif "symbole" in ctx:
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=8, fill="#FEF2F2", outline="#DC2626", width=2)
        d.text((26, h // 2 - 20), "Ω    α    β    ©    §", fill="#991B1B", font=f_big)

    elif "tableau" in ctx or "cellule" in ctx:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F8FAFC", outline="#0284C7", width=2)
        rows, cols = 3, 3
        cw = (w - 48) // cols
        ch = (h - 48) // rows
        for r in range(rows):
            for c in range(cols):
                x1, y1 = 24 + c * cw, 24 + r * ch
                fill_c = "#DBEAFE" if r == 0 else "#FFFFFF"
                d.rectangle([x1, y1, x1 + cw, y1 + ch], fill=fill_c, outline="#334155", width=2)

    elif "interligne" in ctx or "espacement" in ctx or "alignement" in ctx:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F8FAFC", outline="#2563EB", width=2)
        for idx, yl in enumerate(range(28, h - 24, 24)):
            d.line([(36, yl), (w - 28, yl)], fill="#1E293B", width=3)
        d.line([(20, 28), (20, h - 28)], fill="#DC2626", width=3)

    else:
        # Aperçu de document Word avec titre et paragraphe
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F8FAFC", outline="#2563EB", width=2)
        titre = info["titre"][:34] if info["titre"] else "Mise en forme Word"
        d.text((22, 22), titre, fill="#1E3A8A", font=f_sm)
        for idx, yl in enumerate(range(54, h - 22, 16)):
            larg = w - 36 if idx % 2 == 0 else int(w * 0.7)
            d.line([(22, yl), (larg, yl)], fill="#475569", width=3)

    return img


def main() -> None:
    mapping = analyser_pages_et_images(PROJECT_DIR)
    count = 0
    for rel_path, info in sorted(mapping.items()):
        cible = PROJECT_DIR / rel_path
        visuel = dessiner_visuel_adapte(rel_path, info)
        enregistrer_image(visuel, cible)
        count += 1
        print(f"[OK] Page {info['page']} -> {rel_path}")

    print(f"\nTerminé : {count} image(s) générée(s) en adéquation avec les questions dans {PROJECT_DIR}")


if __name__ == "__main__":
    main()