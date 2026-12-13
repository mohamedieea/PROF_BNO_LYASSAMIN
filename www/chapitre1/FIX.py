import os

dossier = "img"

if os.path.exists(dossier):
    compteur = 0
    for racine, sous_dossiers, fichiers in os.walk(dossier):
        for fichier in fichiers:
            if fichier.endswith(".PNG"):
                ancien_chemin = os.path.join(racine, fichier)
                nouveau_nom = fichier[:-4] + ".png"
                nouveau_chemin = os.path.join(racine, nouveau_nom)
                
                # Sous Windows, passer par un nom temporaire force le changement de casse
                chemin_temp = ancien_chemin + ".tmp"
                os.rename(ancien_chemin, chemin_temp)
                os.rename(chemin_temp, nouveau_chemin)
                
                print(f"Renommé : {fichier} -> {nouveau_nom}")
                compteur += 1
                
    print(f"\nTerminé ! {compteur} image(s) renommée(s) en .png.")
else:
    print(f"Erreur : Le dossier '{dossier}' est introuvable.")