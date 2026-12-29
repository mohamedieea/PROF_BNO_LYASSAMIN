#!/usr/bin/env python3
"""Améliore les pages de cours du dossier www/ (à placer à côté de index.html).

    python ameliorer_pages.py              applique (avec sauvegarde automatique)
    python ameliorer_pages.py --essai      montre ce qui serait fait, sans rien écrire

Ajoute à chaque page : style adapté au téléphone, bouton Accueil,
liens Leçon précédente / suivante (dans l'ordre de index.html).
Relancer le script ne crée pas de doublons.
"""
import html
import os
import re
import shutil
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

RACINE = Path(__file__).resolve().parent

CSS = """<style>
body{font-family:"Readex Pro",system-ui,sans-serif;line-height:1.65;overflow-wrap:break-word}
img,video{max-width:100%;height:auto}
iframe{max-width:100%}
table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse}
td,th{border:1px solid #9ab;padding:6px 10px}
pre{overflow-x:auto}
.nav-cours{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;margin:12px 0;padding:10px;background:#10384a;border-bottom:4px solid #f0b63f;border-radius:8px}
.nav-cours a{color:#fff!important;text-decoration:none;font-weight:700;padding:6px 12px;border:1px solid #f0b63f;border-radius:6px}
.nav-cours a:hover,.nav-cours a:focus-visible{background:#f0b63f;color:#10384a!important}
@media print{.nav-cours{display:none}}
</style>"""


class Liens(HTMLParser):
    """Relève, dans l'ordre, les liens de index.html vers www/*.html."""
    def __init__(self):
        super().__init__()
        self.pages = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href") or ""
        if tag == "a" and href.startswith("www/") and href.endswith(".html"):
            page = (RACINE / unquote(href)).resolve()
            if page not in self.pages:
                self.pages.append(page)


def lire(chemin):
    brut = chemin.read_bytes()
    for encodage in ("utf-8-sig", "cp1252"):
        try:
            texte = brut.decode(encodage)
        except UnicodeDecodeError:
            continue
        if encodage == "utf-8-sig" and not brut.startswith(b"\xef\xbb\xbf"):
            encodage = "utf-8"
        return texte, encodage
    raise ValueError("encodage non reconnu")


def bloc(nom, contenu):
    return f"<!--{nom}-debut-->{contenu}<!--{nom}-fin-->"


def lien(depuis, vers, texte):
    url = Path(os.path.relpath(vers, depuis.parent)).as_posix()
    return f'<a href="{html.escape(url)}">{texte}</a>'


def ameliorer(texte, page, ordre):
    # Retire les ajouts d'une exécution précédente
    texte = re.sub(r"<!--(cours-\w+)-debut-->.*?<!--\1-fin-->", "", texte, flags=re.S)
    fin_head = re.search(r"</head\s*>", texte, re.I)
    debut_body = re.search(r"<body\b[^>]*>", texte, re.I)
    if not fin_head or not debut_body:
        return None

    liens = [lien(page, RACINE / "index.html", "Accueil")]
    if page in ordre:
        i = ordre.index(page)
        # Précédent / suivant restent dans le même dossier de cours
        if i > 0 and ordre[i - 1].parent == page.parent and ordre[i - 1].exists():
            liens.insert(0, lien(page, ordre[i - 1], "Leçon précédente"))
        if i + 1 < len(ordre) and ordre[i + 1].parent == page.parent and ordre[i + 1].exists():
            liens.append(lien(page, ordre[i + 1], "Leçon suivante"))
    nav = bloc("cours-nav", f'<nav class="nav-cours">{"".join(liens)}</nav>')

    tete = CSS
    if not re.search(r"name\s*=\s*[\"']?viewport", texte, re.I):
        tete = '<meta name="viewport" content="width=device-width, initial-scale=1">' + tete

    # Insertion de la fin vers le début pour garder des positions valides
    fins = list(re.finditer(r"</body\s*>", texte, re.I))
    pos = fins[-1].start() if fins else len(texte)
    texte = texte[:pos] + nav + texte[pos:]
    texte = texte[:debut_body.end()] + nav + texte[debut_body.end():]
    return texte[:fin_head.start()] + bloc("cours-style", tete) + texte[fin_head.start():]


def main():
    essai = "--essai" in sys.argv
    index, www = RACINE / "index.html", RACINE / "www"
    if not index.is_file() or not www.is_dir():
        sys.exit("Placez ce script dans le dossier qui contient index.html et www/")

    analyse = Liens()
    analyse.feed(lire(index)[0])
    ordre = analyse.pages
    sauvegarde = RACINE / f"sauvegarde_www_{datetime.now():%Y%m%d_%H%M%S}"
    if not essai:
        shutil.copytree(www, sauvegarde)
        print("Sauvegarde :", sauvegarde.name)

    nombre = 0
    for page in sorted(www.rglob("*.html")):
        nom = page.relative_to(RACINE).as_posix()
        try:
            texte, encodage = lire(page)
            nouveau = ameliorer(texte, page.resolve(), ordre)
            if nouveau is None:
                print("Ignorée (pas de </head> ou <body>) :", nom)
                continue
            if not essai:
                page.write_bytes(nouveau.encode(encodage))
            nombre += 1
            print("À modifier :" if essai else "Modifiée :", nom)
        except (OSError, ValueError) as erreur:
            print("Erreur :", nom, erreur)

    for manquante in (p for p in ordre if not p.exists()):
        print("Lien cassé dans index.html :", manquante.relative_to(RACINE).as_posix())
    print(f"{nombre} page(s) {'concernée(s)' if essai else 'améliorée(s)'}.")


if __name__ == "__main__":
    main()
