import os
import re

def fix_site_navigation():
    print("--- Correction ciblée des liens de navigation ---")

    # 1. Corriger index.html à la racine : s'assurer que les liens vers les chapitres pointent vers www/...
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
            root_content = f.read()

        # Ajouter www/ devant les liens locaux vers les dossiers (sauf si www/ ou http/https/# est déjà présent)
        def add_www_prefix(match):
            attr = match.group(1)
            quote = match.group(2)
            path = match.group(3)
            if path.startswith(("http://", "https://", "#", "mailto:", "www/", "/", "../")):
                return match.group(0)
            # Vérifier si le premier segment du chemin correspond à un sous-dossier dans www/
            first_segment = path.split("/")[0]
            if os.path.isdir(os.path.join("www", first_segment)):
                return f'{attr}={quote}www/{path}{quote}'
            return match.group(0)

        new_root_content = re.sub(
            r'\b(href|src)\s*=\s*(["\'])([^"\']+)\2',
            add_www_prefix,
            root_content,
            flags=re.IGNORECASE
        )

        if new_root_content != root_content:
            with open("index.html", "w", encoding="utf-8") as f:
                f.write(new_root_content)
            print("Corrigé : index.html (liens des chapitres pointent vers www/)")
        else:
            print("Aucune modification nécessaire dans index.html")

    # 2. Corriger le lien Accueil (index.html) dans toutes les pages à l'intérieur de www/
    modified_subpages = 0
    if os.path.exists("www"):
        for root, dirs, files in os.walk("www"):
            # Calculer le niveau de profondeur par rapport à la racine du dépôt
            rel_dir = os.path.relpath(root, ".")
            depth = len(rel_dir.split(os.sep))
            back_to_root = "../" * depth + "index.html"

            for file in files:
                if file.lower().endswith((".html", ".htm")):
                    filepath = os.path.join(root, file)
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()

                    # Remplacer tout lien pointant vers index.html (ex: index.html, ../index.html, ../www/index.html)
                    new_content, count = re.subn(
                        r'href\s*=\s*(["\'])(?:[^"\']*?/)?index\.html\1',
                        f'href=\\1{back_to_root}\\1',
                        content,
                        flags=re.IGNORECASE
                    )

                    if count > 0 and new_content != content:
                        with open(filepath, "w", encoding="utf-8") as f:
                            f.write(new_content)
                        print(f"Corrigé ({count} lien(s) Accueil -> {back_to_root}) : {filepath}")
                        modified_subpages += 1

    print(f"\n--- Terminé : {modified_subpages} page(s) de cours mise(s) à jour ---")
    print("Vous pouvez maintenant faire Commit et Push dans GitHub Desktop.")

if __name__ == "__main__":
    fix_site_navigation()