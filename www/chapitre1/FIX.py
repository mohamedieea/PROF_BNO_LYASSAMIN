import os
import re

dossier_chapitre = os.path.dirname(os.path.abspath(__file__))
dossier_img = os.path.join(dossier_chapitre, "img")

# Indexer les fichiers du dossier img par nom complet ET par nom sans extension
par_nom_complet = {}
par_nom_sans_ext = {}

if os.path.exists(dossier_img):
    for f in os.listdir(dossier_img):
        par_nom_complet[f.lower()] = f
        base = os.path.splitext(f)[0].lower()
        par_nom_sans_ext[base] = f

def corriger_balise(match):
    prefixe = match.group(1)   # src=" ou href="
    chemin = match.group(2)
    suffixe = match.group(3)

    if chemin.startswith(("http://", "https://", "data:", "#")):
        return match.group(0)

    nom_fichier = os.path.basename(chemin.split("?")[0]).lower()
    nom_sans_ext = os.path.splitext(nom_fichier)[0]

    # 1. Correspondance exacte (ex: telecharger.png -> img/telecharger.png)
    if nom_fichier in par_nom_complet:
        return f"{prefixe}img/{par_nom_complet[nom_fichier]}{suffixe}"

    # 2. Correspondance même si l'extension diffère (ex: 2.png -> img/2.jpg)
    if nom_sans_ext in par_nom_sans_ext:
        return f"{prefixe}img/{par_nom_sans_ext[nom_sans_ext]}{suffixe}"

    return match.group(0)

fichiers_modifies = 0
for fichier in os.listdir(dossier_chapitre):
    if fichier.endswith(".html"):
        chemin_html = os.path.join(dossier_chapitre, fichier)
        with open(chemin_html, "r", encoding="utf-8", errors="ignore") as f:
            contenu = f.read()

        nouveau_contenu = re.sub(
            r'(\b(?:src|href)=["\'])([^"\']+)(["\'])',
            corriger_balise,
            contenu,
            flags=re.IGNORECASE
        )

        if nouveau_contenu != contenu:
            with open(chemin_html, "w", encoding="utf-8") as f:
                f.write(nouveau_contenu)
            print(f"✔ Liens corrigés dans : {fichier}")
            fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")