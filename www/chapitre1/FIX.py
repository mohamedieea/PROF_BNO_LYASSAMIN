import os
import re

# Chemin vers le dossier racine de votre site (à adapter si besoin)
dossier_site = r"C:\Users\VotreNom\Documents\GitHub\PROF_BNO_LYASSAMIN\www"

# Expression régulière qui cible .PNG suivi d'un guillemet (' ou "), d'un espace ou d'un >
motif = re.compile(r'\.PNG(?=[\'"\s>])')

fichiers_modifies = 0

for racine, dossiers, fichiers in os.walk(dossier_site):
    for fichier in fichiers:
        if fichier.lower().endswith(".html"):
            chemin_complet = os.path.join(racine, fichier)
            
            with open(chemin_complet, "r", encoding="utf-8") as f:
                contenu = f.read()
            
            nouveau_contenu, nb_remplacements = motif.subn(".png", contenu)
            
            if nb_remplacements > 0:
                with open(chemin_complet, "w", encoding="utf-8") as f:
                    f.write(nouveau_contenu)
                print(f"✅ {fichier} : {nb_remplacements} extension(s) corrigée(s)")
                fichiers_modifies += 1

print(f"\nTerminé ! {fichiers_modifies} fichier(s) HTML mis à jour.")