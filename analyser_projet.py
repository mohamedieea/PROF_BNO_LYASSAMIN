"""À placer à côté de index.html, puis : python analyser_projet.py
Analyse le projet. Rien n'est supprimé : après confirmation, les fichiers inutiles
sont DÉPLACÉS dans un dossier à côté du projet."""
import os, re, shutil, datetime
from pathlib import Path
from urllib.parse import unquote

R = Path(__file__).resolve().parent
MOI = Path(__file__).name
# toujours gardés
DOSSIERS_GARDES = {".git", ".github", ".vscode", "www"}
FICHIERS_GARDES = {"index.html", "eleve.html", "readme.md", "license", "cname", ".gitignore",
                   ".gitattributes", ".nojekyll", "manifest.json", "sw.js", "favicon.ico", MOI.lower()}
TEXTES = {".html", ".htm", ".js", ".css", ".json"}

if not (R / "index.html").exists():
    raise SystemExit("index.html introuvable : placez ce script à la racine du projet.")

tous = []
for d, sous, noms in os.walk(R):
    sous[:] = [s for s in sous if s != ".git"]
    tous += [Path(d) / n for n in noms]

def garde_toujours(f):
    rel = f.relative_to(R)
    return rel.name.lower() in FICHIERS_GARDES or any(p in DOSSIERS_GARDES for p in rel.parts[:-1])

# on part des pages et on suit les noms de fichiers cités
utilises = {f for f in tous if garde_toujours(f)}
a_lire = list(utilises)
while a_lire:
    f = a_lire.pop()
    if f.suffix.lower() not in TEXTES:
        continue
    texte = unquote(f.read_text(encoding="utf-8", errors="ignore"))
    for g in tous:
        if g not in utilises and re.search(r"(?<![\w.-])" + re.escape(g.name) + r"(?![\w-]|\.\w)", texte):
            utilises.add(g); a_lire.append(g)

inutiles = sorted(f for f in tous if f not in utilises)
rapport = [f"Fichiers : {len(tous)}  |  utilisés : {len(utilises)}  |  inutiles possibles : {len(inutiles)}", ""]
rapport += [f"{f.relative_to(R)}   ({f.stat().st_size // 1024} Ko)" for f in inutiles]
print("\n".join(rapport))
(R.parent / f"rapport_{R.name}.txt").write_text("\n".join(rapport), encoding="utf-8")

if not inutiles:
    raise SystemExit("\nRien à nettoyer.")
if input("\nLisez la liste. Tapez OUI pour déplacer ces fichiers : ").strip() != "OUI":
    raise SystemExit("Aucun changement.")

dest = R.parent / f"{R.name}_inutiles_{datetime.datetime.now():%Y%m%d_%H%M%S}"
for f in inutiles:
    cible = dest / f.relative_to(R)
    cible.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(f), str(cible))
    d = f.parent
    while d != R and not any(d.iterdir()):
        d.rmdir(); d = d.parent
print("Déplacés dans :", dest)
