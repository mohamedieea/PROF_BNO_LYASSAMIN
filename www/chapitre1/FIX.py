import os
import re

dossier_chapitre = os.path.dirname(os.path.abspath(__file__))
dossier_img = os.path.join(dossier_chapitre, "img")

# Lister tous les fichiers réels présents dans img/
par_nom_complet = {}
par_nom_sans_ext = {}

if os.path.exists(dossier_img):
    for f in os.listdir(dossier_img):
        par_nom_complet[f.lower()] = f
        base = os.path.splitext(f)[0].lower()
        par_nom_sans_ext[base] = f
else:
    print("ERREUR : Le dossier 'img' est introuvable !")

balise_favicon = '<link rel="icon" href="data:image/x-icon;base64,AAABAAEAAQEAAAEAIAAwAAAAFgAAACgAAAABAAAAAgAAAAEAIAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAA==" type="image/x-icon">'

def corriger_tout_chemin(match):
    prefixe = match.group(1)   # ex: src=" ou href="
    chemin = match.group(2)
    suffixe = match.group(3)

    if chemin.startswith(("http://", "https://", "data:", "#")):
        return match.group(0)

    # Extraire le nom du fichier (ex: ../telecharger.png -> telecharger.png)
    nom_fichier = os.path.basename(chemin.split("?")[0]).lower()
    nom_sans_ext = os.path.splitext(nom_fichier)[0]

    # 1. Si le fichier exact existe dans img/ (ex: telecharger.png)
    if nom_fichier in par_nom_complet:
        return f"{prefixe}img/{par_nom_complet[nom_fichier]}{suffixe}"

    # 2. Si le fichier existe dans img/ avec une autre extension (ex: 2.png -> 2.jpg)
    if nom_sans_ext in par_nom_sans_ext:
        return f"{prefixe}img/{par_nom_sans_ext[nom_sans_ext]}{suffixe}"

    return match.group(0)

fichiers_modifies = 0
for fichier in os.listdir(dossier_chapitre):
    if fichier.endswith(".html"):
        chemin_html = os.path.join(dossier_chapitre, fichier)
        with open(chemin_html, "r", encoding="utf-8", errors="ignore") as f:
            contenu = f.read()

        nouveau_contenu = contenu

        # Remplacer dans tous les attributs src="..." et href="..."
        nouveau_contenu = re.sub(
            r'(\b(?:src|href)\s*=\s*["\'])([^"\']+)(["\'])',
            corriger_tout_chemin,
            nouveau_contenu,
            flags=re.IGNORECASE
        )

        # Ajouter la balise favicon dans <head> si absente
        if 'rel="icon"' not in nouveau_contenu.lower() and "<head>" in nouveau_contenu.lower():
            nouveau_contenu = re.sub(
                r'(<head\b[^>]*>)',
                r'\1\n  ' + balise_favicon,
                nouveau_contenu,
                count=1,
                flags=re.IGNORECASE
            )

        if nouveau_contenu != contenu:
            with open(chemin_html, "w", encoding="utf-8") as f:
                f.write(nouveau_contenu)
            print(f"✔ Corrigé : {fichier}")
            fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")