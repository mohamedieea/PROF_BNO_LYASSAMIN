import os
import re

root_dir = os.getcwd()

# 1. Nettoyer les préfixes en double ou erronés : img/Imageimg/ ou Imageimg/ -> img/
clean_prefix_pattern = re.compile(
    r'((?:src|href)\s*=\s*["\'])(?:\./)?(?:img/)?Imageimg/',
    re.IGNORECASE
)

# 2. Corriger les liens restants qui pointent directement vers une image sans dossier
direct_img_pattern = re.compile(
    r'((?:src|href)\s*=\s*["\'])(?:\./)?([^"\'/\\]+\.(?:jpg|jpeg|png|gif|webp|svg))(["\'])',
    re.IGNORECASE
)

total_modified_files = 0
total_links_fixed = 0

for current_folder, subdirs, files in os.walk(root_dir):
    if ".git" in subdirs:
        subdirs.remove(".git")

    html_files = [f for f in files if f.lower().endswith(".html")]
    if not html_files:
        continue

    # Indexer les vrais noms dans le dossier img/ local pour corriger la casse (.jpg vs .JPG)
    img_dir = os.path.join(current_folder, "img")
    real_images = {}
    if os.path.isdir(img_dir):
        for img_name in os.listdir(img_dir):
            real_images[img_name.lower()] = img_name

    def fix_direct_path(match):
        prefix, filename, suffix = match.groups()
        exact_name = real_images.get(filename.lower(), filename)
        return f'{prefix}img/{exact_name}{suffix}'

    for filename in html_files:
        filepath = os.path.join(current_folder, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(filepath, "r", encoding="latin-1") as f:
                content = f.read()

        # Étape A : supprimer Imageimg/ (et img/Imageimg/) -> img/
        new_content, count_clean = clean_prefix_pattern.subn(r'\1img/', content)

        # Étape B : ajouter img/ aux liens directs restants et ajuster la casse
        new_content, count_direct = direct_img_pattern.subn(fix_direct_path, new_content)

        total_file_changes = count_clean + count_direct
        if new_content != content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            rel_path = os.path.relpath(filepath, root_dir)
            print(f"✅ {rel_path} : {total_file_changes} lien(s) nettoyé(s)/corrigé(s)")
            total_modified_files += 1
            total_links_fixed += total_file_changes

print(f"\nTerminé : {total_links_fixed} lien(s) corrigé(s) dans {total_modified_files} fichier(s) HTML.")