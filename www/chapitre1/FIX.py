import os
import re

HTML_FILE = "carte_mere.html"
IMG_DIRS = ["img", "images"]
TARGET_IMAGES = ["carte3.png", "connecteur2.png", "carteex.png"]

def find_and_fix_images():
    found_files = {}

    # 1. Scanner les dossiers d'images locaux
    for folder in IMG_DIRS:
        if os.path.exists(folder):
            for fname in os.listdir(folder):
                found_files[fname.lower()] = (folder, fname)

    print("=== Diagnostic des 3 images manquantes ===")
    replacements = {}

    for target in TARGET_IMAGES:
        base_name = os.path.splitext(target)[0].lower()
        target_lower = target.lower()

        # Cas A : Le fichier existe avec une casse différente (ex: Carte3.PNG ou CARTE3.png)
        if target_lower in found_files:
            folder, real_name = found_files[target_lower]
            old_path = os.path.join(folder, real_name)
            new_path = os.path.join(folder, target)

            if real_name != target:
                temp_path = old_path + ".tmp"
                os.rename(old_path, temp_path)
                os.rename(temp_path, new_path)
                print(f"[CORRIGÉ CASSE] '{old_path}' renommé en '{new_path}'")
            else:
                print(f"[OK EN LOCAL] '{new_path}' existe déjà -> Pensez à faire Commit + Push sur GitHub Desktop !")

            if folder != "img":
                replacements[f"img/{target}"] = f"{folder}/{target}"

        # Cas B : Le fichier existe avec une autre extension (ex: carte3.jpg ou carte3.jpeg)
        else:
            alt_match = None
            for low_name, (folder, real_name) in found_files.items():
                if os.path.splitext(low_name)[0] == base_name:
                    alt_match = (folder, real_name)
                    break

            if alt_match:
                folder, real_name = alt_match
                print(f"[EXTENSION DIFFÉRENTE] Trouvé '{folder}/{real_name}' au lieu de 'img/{target}'")
                replacements[f"img/{target}"] = f"{folder}/{real_name}"
            else:
                print(f"[MANQUANT] '{target}' est introuvable dans {IMG_DIRS}. Vérifiez où vous avez enregistré cette image.")

    # 2. Mettre à jour carte_mere.html si un chemin ou une extension a changé
    if replacements and os.path.exists(HTML_FILE):
        with open(HTML_FILE, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        for old_ref, new_ref in replacements.items():
            content = content.replace(old_ref, new_ref)
            print(f"[HTML MIS À JOUR] '{old_ref}' -> '{new_ref}' dans {HTML_FILE}")

        with open(HTML_FILE, "w", encoding="utf-8") as f:
            f.write(content)

if __name__ == "__main__":
    find_and_fix_images()