import os
import re

dossier_chapitre = os.path.dirname(os.path.abspath(__file__))

# Balise favicon intégrée en base64 pour supprimer définitivement l'erreur 404 favicon.ico
balise_favicon = '<link rel="icon" href="data:image/x-icon;base64,AAABAAEAAQEAAAEAIAAwAAAAFgAAACgAAAABAAAAAgAAAAEAIAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAA==" type="image/x-icon">'

fichiers_modifies = 0
for fichier in os.listdir(dossier_chapitre):
    if fichier.endswith(".html"):
        chemin_html = os.path.join(dossier_chapitre, fichier)
        with open(chemin_html, "r", encoding="utf-8", errors="ignore") as f:
            contenu = f.read()

        nouveau_contenu = contenu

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
            print(f"✔ Favicon ajouté : {fichier}")
            fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")