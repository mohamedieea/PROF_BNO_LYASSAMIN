import os
import re

dossier_chapitre = os.path.dirname(os.path.abspath(__file__))
dossier_img = os.path.join(dossier_chapitre, "img")

print("Contenu du dossier img/ :", os.listdir(dossier_img) if os.path.exists(dossier_img) else "INTROUVABLE")

balise_favicon = '<link rel="icon" href="data:image/x-icon;base64,AAABAAEAAQEAAAEAIAAwAAAAFgAAACgAAAABAAAAAgAAAAEAIAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAA==" type="image/x-icon">'

fichiers_modifies = 0
for fichier in os.listdir(dossier_chapitre):
    if fichier.endswith(".html"):
        chemin_html = os.path.join(dossier_chapitre, fichier)
        with open(chemin_html, "r", encoding="utf-8", errors="ignore") as f:
            contenu = f.read()

        nouveau = contenu

        # 1. Remplacer ../telecharger.png ou ./telecharger.png par img/telecharger.png
        nouveau = re.sub(r'(?:\.\./|\./)?telecharger\.png', 'img/telecharger.png', nouveau, flags=re.IGNORECASE)

        # 2. Remplacer 2.png (ou img/2.png) par img/2.jpg si 2.jpg existe dans img/
        if os.path.exists(os.path.join(dossier_img, "2.jpg")):
            nouveau = re.sub(r'(?:img/)?2\.png', 'img/2.jpg', nouveau, flags=re.IGNORECASE)

        # 3. Ajouter le favicon dans <head> (même avec retours à la ligne)
        if 'rel="icon"' not in nouveau.lower() and re.search(r'<head\b', nouveau, flags=re.IGNORECASE):
            nouveau = re.sub(
                r'(<head\b[^>]*>)',
                r'\1\n  ' + balise_favicon,
                nouveau,
                count=1,
                flags=re.IGNORECASE
            )

        if nouveau != contenu:
            with open(chemin_html, "w", encoding="utf-8") as f:
                f.write(nouveau)
            print(f"✔ Corrigé : {fichier}")
            fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")