import html
import os
import re
import stat
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent


def trouver_racine_projet() -> Path:
    for candidat in [BASE_DIR, BASE_DIR.parent]:
        if (candidat / "javascript").exists() or list(candidat.glob("*.html")):
            return candidat
    return BASE_DIR


PROJECT_DIR = trouver_racine_projet()
IMAGES_DIR = PROJECT_DIR / "images"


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


def extraire_contexte_pages(racine: Path) -> dict[str, dict]:
    """Associe chaque fichier image à la question de la page et à ses dimensions."""
    mapping: dict[str, dict] = {}
    for js_file in racine.rglob("page*.js"):
        txt = js_file.read_text(encoding="utf-8", errors="ignore")
        for poff_match in re.finditer(r"poff\[\d+\]\s*=\s*\"(.*?)\"\s*;", txt, flags=re.DOTALL):
            xml_raw = poff_match.group(1).replace('\\"', '"').replace("\\/", "/")
            blocs = re.findall(r"<bloc>(.*?)</bloc>", xml_raw, flags=re.DOTALL)

            question_txt = ""
            for b in blocs:
                t_m = re.search(r"<type>(.*?)</type>", b)
                if t_m and t_m.group(1).strip() in ("text", "textscrool", "qcm"):
                    for tag in ("contenu3", "text"):
                        m_tag = re.search(rf"<{tag}><!\[CDATA\[(.*?)\]\]></{tag}>", b, flags=re.DOTALL)
                        if m_tag:
                            clean = re.sub(r"<[^>]+>", " ", html.unescape(m_tag.group(1)))
                            clean = re.sub(r"\s+", " ", clean).strip()
                            if len(clean) > 6 and not re.match(r"^\d+/\d+:?$", clean) and clean != "QCM":
                                question_txt = clean
                                break
                if question_txt:
                    break

            for b in blocs:
                t_m = re.search(r"<type>(.*?)</type>", b)
                if t_m and t_m.group(1).strip() == "img":
                    s_m = re.search(r"<src>(.*?)</src>", b)
                    w_m = re.search(r"<w>(\d+)</w>", b)
                    h_m = re.search(r"<h>(\d+)</h>", b)
                    if s_m:
                        rel = nettoyer_nom(s_m.group(1))
                        if not rel.startswith(("images/", "fx/")):
                            rel = f"images/{rel}"
                        w = max(120, int(w_m.group(1)) * 2) if w_m else 360
                        h = max(90, int(h_m.group(1)) * 2) if h_m else 200
                        mapping[rel] = {"question": question_txt.lower(), "w": w, "h": h}
    return mapping


def dessiner_visuel_question(rel_path: str, question: str, w: int, h: int) -> Image.Image:
    nom = Path(rel_path).name.lower()
    suffix = Path(rel_path).suffix.lower()
    mode = "RGB" if suffix in (".jpg", ".jpeg", ".gif") else "RGBA"
    bg = "#FFFFFF" if mode == "RGB" else (255, 255, 255, 255)
    img = Image.new(mode, (w, h), bg)
    d = ImageDraw.Draw(img)

    f_titre = get_font(max(13, min(22, h // 6)))
    f_texte = get_font(max(11, min(16, h // 9)))
    f_petit = get_font(max(10, min(13, h // 12)))

    d.rectangle([2, 2, w - 3, h - 3], outline="#1E40AF", width=2)

    # Reproduire la mise en forme (pinceau / format painter)
    if "reproduire" in question or "logdgv" in nom:
        d.rounded_rectangle([14, 14, w - 14, h - 14], radius=8, fill="#EFF6FF", outline="#2563EB", width=2)
        d.text((24, 20), "Source (Gras / Bleu)", fill="#1D4ED8", font=f_texte)
        d.rounded_rectangle([24, 52, w - 24, 86], radius=6, fill="#DBEAFE", outline="#1D4ED8", width=2)
        d.text((34, 60), "Reproduire la mise en forme", fill="#1E3A8A", font=f_texte)
        d.text((24, 104), "-> Cible mise en forme", fill="#047857", font=f_texte)

    # Colonnes dans un paragraphe / document
    elif "colonne" in question or "vcttng" in nom:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F8FAFC", outline="#0284C7", width=2)
        nb_cols = 3 if "trois" in question or "3" in question else 2
        marge_x = 22
        espace = 14
        col_w = max(40, (w - 2 * marge_x - (nb_cols - 1) * espace) // nb_cols)
        for c in range(nb_cols):
            cx1 = marge_x + c * (col_w + espace)
            cx2 = cx1 + col_w
            d.rectangle([cx1, 24, cx2, h - 24], fill="#FFFFFF", outline="#94A3B8", width=2)
            for y_line in range(36, h - 30, 14):
                d.line([(cx1 + 8, y_line), (cx2 - 8, y_line)], fill="#334155", width=2)

    # Portrait ou Paysage (orientation de page)
    elif "portrait" in question or "paysage" in question or "portarit" in nom:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#FFFBEB", outline="#D97706", width=2)
        # Feuille Portrait à gauche
        d.rectangle([28, 28, 92, h - 28], fill="#FFFFFF", outline="#1D4ED8", width=3)
        d.text((32, h // 2 - 8), "Portrait", fill="#1E3A8A", font=f_petit)
        # Feuille Paysage à droite
        pw = min(140, w // 2 - 20)
        ph = max(60, h // 2)
        py = (h - ph) // 2
        d.rectangle([w - pw - 24, py, w - 24, py + ph], fill="#FFFFFF", outline="#059669", width=3)
        d.text((w - pw - 14, py + ph // 2 - 8), "Paysage", fill="#065F46", font=f_petit)

    # Alerte / consignes (caution.png)
    elif "caution" in nom or "plusieurs" in question:
        d.rounded_rectangle([8, 8, w - 8, h - 8], radius=8, fill="#FEF3C7", outline="#D97706", width=2)
        d.polygon([(w // 2, 14), (w - 16, h - 16), (16, h - 16)], fill="#FDE68A", outline="#B45309")
        d.text((w // 2 - 4, h // 2 - 6), "!", fill="#92400E", font=f_titre)

    # Visuel générique clair lié à la mise en forme Word
    else:
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=8, fill="#F1F5F9", outline="#475569", width=2)
        d.rectangle([22, 22, w - 22, 42], fill="#E2E8F0", outline="#94A3B8", width=1)
        d.text((30, 25), "En-tete / Mise en page", fill="#334155", font=f_petit)
        for y_l in range(58, h - 46, 16):
            d.line([(26, y_l), (w - 26, y_l)], fill="#1E293B", width=2)
        d.rectangle([22, h - 38, w - 22, h - 18], fill="#E2E8F0", outline="#94A3B8", width=1)
        d.text((30, h - 35), "Pied de page", fill="#334155", font=f_petit)

    return img


def main() -> None:
    ctx = extraire_contexte_pages(PROJECT_DIR)
    # Inclure aussi les images connues du chapitre 5 si absentes
    defaults = {
        "images/imglogdgv17143.png": {"question": "reproduire la mise en forme", "w": 288, "h": 288},
        "images/imgvcttng304885.png": {"question": "colonnes", "w": 680, "h": 180},
        "images/caution.png": {"question": "caution", "w": 124, "h": 124},
        "images/portarit.jpg": {"question": "portrait ou paysage", "w": 288, "h": 288},
        "images/bilan.png": {"question": "bilan", "w": 240, "h": 200},
        "images/fond-white.png": {"question": "", "w": 960, "h": 720},
    }
    for k, v in defaults.items():
        ctx.setdefault(k, v)

    generees = 0
    for rel_path, info in sorted(ctx.items()):
        if "fond-white" in rel_path.lower():
            visuel = Image.new("RGB", (960, 720), "#FFFFFF")
        else:
            visuel = dessiner_visuel_question(rel_path, info.get("question", ""), info["w"], info["h"])
        enregistrer_image(visuel, PROJECT_DIR / rel_path)
        generees += 1

    print(f"Génération terminée : {generees} image(s) mise(s) à jour dans {IMAGES_DIR}")


if __name__ == "__main__":
    main()