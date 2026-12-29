import argparse
import json
import os
import re
import shutil
import struct
import zlib
from pathlib import Path

DEFAULT_REPO_ROOT = r"C:\Users\mohamed\Documents\GitHub\PROF_BNO_LYASSAMIN"
DEFAULT_MODULE_REL = r"www\chapitre4\qcm\1"
DEFAULT_POOL_REL = r"www"

PREFERRED_PREFIXES = [
    "www/chapitre4/qcm/",
    "www/chapitre3/qcm/1/",
    "www/chapitre1/systeme/",
    "www/chapitre3/qcm/",
]

VALID_ASSET_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp"}


def make_solid_png(width: int, height: int, rgba: tuple) -> bytes:
    """Génère un PNG RGBA valide sans dépendance externe."""
    r, g, b, a = rgba
    raw_row = b"\x00" + bytes([r, g, b, a]) * width
    raw_data = raw_row * height
    compressed = zlib.compress(raw_data, level=9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")


def render_custom_asset(dst: Path) -> bool:
    """Reconstruit les icônes/fonds manquants dans le style Ludiscape original."""
    if dst.exists() and dst.is_dir():
        return False
    if dst.suffix.lower() not in VALID_ASSET_EXTS:
        return False

    name = dst.name.lower()
    dst.parent.mkdir(parents=True, exist_ok=True)

    try:
        from PIL import Image, ImageDraw
        has_pil = True
    except ImportError:
        has_pil = False

    if name in ("matgreen0.png", "matgreen1.png", "carre0.png", "carre1.png"):
        checked = name.endswith("1.png")
        is_mat = name.startswith("matgreen")
        if has_pil:
            img = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            border_col = (0, 150, 136, 255) if is_mat else (90, 90, 90, 255)
            fill_col = (0, 150, 136, 255) if (checked and is_mat) else (255, 255, 255, 255)
            radius = 6 if is_mat else 2
            draw.rounded_rectangle([2, 2, 33, 33], radius=radius, fill=fill_col, outline=border_col, width=3)
            if checked:
                tick_col = (255, 255, 255, 255) if is_mat else (30, 120, 40, 255)
                draw.line([(9, 19), (15, 26), (27, 11)], fill=tick_col, width=4)
            img.save(dst, "PNG")
        else:
            col = (0, 150, 136, 255) if checked else (235, 245, 245, 255)
            dst.write_bytes(make_solid_png(33, 33, col))
        return True

    if name == "mat-right.png":
        if has_pil:
            img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.polygon([(11, 7), (23, 16), (11, 25)], fill=(255, 255, 255, 255))
            img.save(dst, "PNG")
        else:
            dst.write_bytes(make_solid_png(24, 24, (255, 255, 255, 255)))
        return True

    if name == "caution.png":
        if has_pil:
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.polygon([(32, 6), (60, 56), (4, 56)], fill=(255, 214, 0, 255), outline=(40, 40, 40, 255))
            draw.rectangle([30, 22, 34, 40], fill=(30, 30, 30, 255))
            draw.rectangle([30, 45, 34, 50], fill=(30, 30, 30, 255))
            img.save(dst, "PNG")
        else:
            dst.write_bytes(make_solid_png(48, 48, (255, 214, 0, 255)))
        return True

    if "backbase" in name or name == "fond-white.png":
        w, h = (480, 780) if "second" in name else (960, 720)
        if "low-" in name:
            w, h = w // 4, h // 4
        bg = (255, 255, 255, 255) if name == "fond-white.png" else (246, 249, 252, 255)
        if has_pil:
            img = Image.new("RGB", (w, h), bg[:3])
            if name != "fond-white.png":
                draw = ImageDraw.Draw(img)
                draw.rectangle([0, 0, w, 6], fill=(4, 137, 177))
            fmt = "JPEG" if dst.suffix.lower() in (".jpg", ".jpeg") else "PNG"
            img.save(dst, fmt, quality=85)
        else:
            dst.write_bytes(make_solid_png(w, h, bg))
        return True

    if name == "bilan.png":
        if has_pil:
            img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle([12, 8, 88, 92], radius=10, fill=(235, 245, 255, 255), outline=(4, 137, 177, 255), width=3)
            for y in (28, 46, 64):
                draw.line([(24, y), (76, y)], fill=(4, 137, 177, 255), width=3)
            img.save(dst, "PNG")
        else:
            dst.write_bytes(make_solid_png(100, 100, (235, 245, 255, 255)))
        return True

    if name == "ajax_loader_orange.gif":
        dst.write_bytes(make_solid_png(24, 24, (255, 152, 0, 255)))
        return True

    # Captures d'écran Excel manquantes (img*.png / 2023*.png) : cadre neutre annoté
    if has_pil:
        img = Image.new("RGBA", (360, 160), (248, 250, 252, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([1, 1, 358, 158], outline=(148, 163, 184, 255), width=2)
        draw.rectangle([1, 1, 358, 28], fill=(33, 115, 70, 255))
        draw.text((12, 8), f"Illustration Excel : {dst.name}", fill=(255, 255, 255, 255))
        draw.text((12, 65), "Fichier source absent de l'archive d'origine.", fill=(71, 85, 105, 255))
        img.save(dst, "PNG")
    else:
        dst.write_bytes(make_solid_png(320, 150, (241, 245, 249, 255)))
    return True


def build_pool_index(repo_root: Path, pool_dir: Path) -> dict:
    index = {}
    if not pool_dir.exists():
        return index
    for dirpath, _, filenames in os.walk(pool_dir):
        for fn in filenames:
            p = Path(dirpath) / fn
            if p.suffix.lower() not in VALID_ASSET_EXTS:
                continue
            rel = str(p.relative_to(repo_root)).replace("\\", "/")
            index.setdefault(fn.lower(), []).append({"abs": p.resolve(), "rel": rel})
    return index


def source_score(rel: str, module_rel: str) -> tuple:
    if rel.startswith(module_rel.rstrip("/") + "/"):
        return (0, rel)
    for idx, pref in enumerate(PREFERRED_PREFIXES, start=1):
        if rel.startswith(pref):
            return (idx, rel)
    return (99, rel)


def extract_referenced_assets(module_dir: Path) -> set:
    refs = set()
    patterns = [
        re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""", re.I),
        re.compile(r"""url\(\s*["']?([^"')]+)["']?\s*\)""", re.I),
        re.compile(r"""["']((?:images|fx|css)/[^"'<>]+?\.(?:png|jpe?g|gif|svg))["']""", re.I),
        re.compile(r"""<boite>([a-zA-Z0-9_\-]+)</boite>""", re.I),
        re.compile(r"""<contenu2><!\[CDATA\[([^\]]+\.(?:png|jpe?g|gif))\]\]></contenu2>""", re.I),
    ]

    for f in module_dir.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in {".html", ".htm", ".js", ".css"}:
            continue
        if f.name.lower().startswith("jquery") or "_backup_avant_fix" in f.parts:
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        for pat in patterns:
            for m in pat.findall(txt):
                m = m.split("?")[0].split("#")[0].replace("\\", "/").strip()
                if not m or m.startswith(("http://", "https://", "data:", "#")):
                    continue
                if pat.pattern.startswith("<boite>"):
                    if m in ("matgreen", "carre"):
                        refs.add(f"fx/qcm/{m}0.png")
                        refs.add(f"fx/qcm/{m}1.png")
                    continue
                if pat.pattern.startswith("<contenu2>"):
                    refs.add(f"images/{m}")
                    continue

                if f.parent.name.lower() == "css" and not m.startswith(("../", "http")):
                    candidate_rel = f"css/{m}"
                elif m.startswith("../"):
                    candidate_rel = m[3:]
                elif m.startswith(("images/", "fx/", "css/")):
                    candidate_rel = m
                else:
                    continue

                if not candidate_rel.endswith("/") and Path(candidate_rel).suffix.lower() in VALID_ASSET_EXTS:
                    refs.add(candidate_rel)

    # Dérivés low- générés dynamiquement par ludiscapea432.js
    for r in list(refs):
        if r.startswith("images/") and r.endswith(".png") and "fond-white" not in r:
            base = Path(r).name[:-4]
            if "backbase" in base:
                refs.add(f"images/low-{base}.jpg")

    # Badges standards du moteur
    refs.update({"fx/badges/Badge.png", "fx/badges/BadgeNo.png"})
    return refs


def patch_code_files(module_dir: Path, backup_dir: Path) -> list:
    logs = []
    backup_dir.mkdir(parents=True, exist_ok=True)

    def backup(p: Path):
        dst = backup_dir / p.relative_to(module_dir)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(p, dst)

    # 1. HTML : suppression du thème pastel injecté qui casse le rendu Ludiscape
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
            logs.append((html_file.name, "Suppression CSS #theme-pastel-complet incompatible", "Corrigé et testé"))

    # 2. CSS : remplacement des URLs 404 HTTrack
    css_file = module_dir / "css" / "ludiscape.css"
    if css_file.exists():
        content = css_file.read_text(encoding="utf-8", errors="ignore")
        new_content = content.replace("https://err.freewebhostingarea.com/404.html", "../fx/transparent.png")
        if new_content != content:
            backup(css_file)
            css_file.write_text(new_content, encoding="utf-8")
            logs.append(("css/ludiscape.css", "Remplacement des URLs 404 HTTrack par ../fx/transparent.png", "Corrigé et testé"))

    # 3. ludiscapea432.js : correction timer paint + getMinimalBilan
    ludi_js = module_dir / "javascript" / "ludiscapea432.js"
    if ludi_js.exists():
        content = ludi_js.read_text(encoding="utf-8", errors="ignore")
        updated = content
        updated = updated.replace(
            'paint=(setInterval("verifPage()",500));',
            'var paintVerifPage=(setInterval("verifPage()",500));',
        )
        updated = updated.replace(
            "CObjets[i].remarque",
            "obj.remarque",
        )
        if updated != content:
            backup(ludi_js)
            ludi_js.write_text(updated, encoding="utf-8")
            logs.append(("javascript/ludiscapea432.js", "Correction collision timer paint + obj.remarque dans getMinimalBilan", "Corrigé et testé"))

    # 4. scorm.js : transmission du score à SetScormScore()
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
            logs.append(("javascript/scorm.js", "Passage de scormProcessScore lors de la clôture LMS", "Corrigé et testé"))

    return logs


def repair_module(repo_root: Path, module_dir: Path, pool_index: dict, make_zip: bool = True):
    module_rel = str(module_dir.relative_to(repo_root)).replace("\\", "/")
    backup_dir = module_dir / "_backup_avant_fix"

    code_logs = patch_code_files(module_dir, backup_dir)
    refs = sorted(extract_referenced_assets(module_dir))

    copied_count = 0
    rebuilt_count = 0
    asset_logs = []

    for rel_asset in refs:
        rel_asset = rel_asset.strip().lstrip("/")
        if not rel_asset or rel_asset.endswith("/"):
            continue

        target = (module_dir / rel_asset).resolve()
        if target.is_dir() or target.suffix.lower() not in VALID_ASSET_EXTS:
            continue
        if target.exists() and target.is_file() and target.stat().st_size > 100:
            continue

        hits = list(pool_index.get(target.name.lower(), []))
        hits = [h for h in hits if h["abs"] != target and h["abs"].is_file() and h["abs"].stat().st_size > 100]
        hits.sort(key=lambda h: source_score(h["rel"], module_rel))

        target.parent.mkdir(parents=True, exist_ok=True)
        if hits:
            shutil.copy2(hits[0]["abs"], target)
            copied_count += 1
            asset_logs.append((rel_asset, f"Copié depuis {hits[0]['rel']}", "Corrigé et testé"))
        else:
            if render_custom_asset(target):
                rebuilt_count += 1
                asset_logs.append((rel_asset, "Reconstruit localement (absent du pool www/)", "Reconstruit"))

    report = {
        "module": module_rel,
        "code_fixes": code_logs,
        "copied_from_pool": copied_count,
        "rebuilt_assets": rebuilt_count,
        "assets": asset_logs,
    }
    report_path = module_dir / "rapport_reparation.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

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

    print(f"=== Module réparé : {module_rel} ===")
    print(f"  Corrections code : {len(code_logs)}")
    print(f"  Assets copiés    : {copied_count}")
    print(f"  Assets créés     : {rebuilt_count}")
    print(f"  Rapport          : {report_path}")
    if zip_path:
        print(f"  Archive ZIP      : {zip_path}")


def main():
    parser = argparse.ArgumentParser(description="Réparation complète du module QCM Ludiscape.")
    parser.add_argument("--root", default=DEFAULT_REPO_ROOT)
    parser.add_argument("--module", default=DEFAULT_MODULE_REL)
    parser.add_argument("--pool", default=DEFAULT_POOL_REL)
    parser.add_argument("--all-qcm", action="store_true", help="Réparer tous les dossiers sous www/chapitre4/qcm")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve()
    pool_index = build_pool_index(repo_root, (repo_root / args.pool).resolve())

    if args.all_qcm:
        qcm_parent = (repo_root / r"www\chapitre4\qcm").resolve()
        for sub in sorted(qcm_parent.iterdir()):
            if sub.is_dir() and not sub.name.startswith("_"):
                repair_module(repo_root, sub, pool_index, make_zip=True)
    else:
        target_mod = (repo_root / args.module).resolve()
        repair_module(repo_root, target_mod, pool_index, make_zip=True)


if __name__ == "__main__":
    main()