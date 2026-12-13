import os
import re

dossier_chapitre = os.path.dirname(os.path.abspath(__file__))
dossier_img = os.path.join(dossier_chapitre, "img")

images_locales = {}
if os.path.exists(dossier_img):
    for f in os.listdir(dossier_img):
        images_locales[f.lower()] = f
else:
    print("Attention : Le dossier 'img' est introuvable à côté du script !")

def corriger_chemin(match):
    attribut = match.group(1)
    chemin_complet = match.group(2)
    guillemet = match.group(3)

    if chemin_complet.startswith(("http://", "https://", "data:", "#")):
        return match.group(0)

    nom_fichier = os.path.basename(chemin_complet.split("?")[0])
    nom_minuscule = nom_fichier.lower()

    if nom_minuscule in images_locales:
        vrai_nom = images_locales[nom_minuscule]
        return f"{attribut}img/{vrai_nom}{guillemet}"

    return match.group(0)

fichiers_modifies = 0
for fichier in os.listdir(dossier_chapitre):
    if fichier.endswith(".html"):
        chemin_html = os.path.join(dossier_chapitre, fichier)
        with open(chemin_html, "r", encoding="utf-8", errors="ignore") as f:
            contenu = f.read()

        nouveau_contenu = re.sub(
            r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])',
            corriger_chemin,
            contenu,
            flags=re.IGNORECASE
        )

        if nouveau_contenu != contenu:
            with open(chemin_html, "w", encoding="utf-8") as f:
                f.write(nouveau_contenu)
            print(f"✔ Corrigé : {fichier}")
            fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")