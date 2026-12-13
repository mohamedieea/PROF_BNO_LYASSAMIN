import os
import re

def clean_www_in_html():
    print("--- Recherche et correction des liens contenant 'www/' ---")
    modified_files = 0
    total_replacements = 0

    for root, dirs, files in os.walk("."):
        # Ignorer les dossiers techniques
        dirs[:] = [d for d in dirs if d not in {".git", ".github", "node_modules", "android", "www"}]

        for file in files:
            if file.lower().endswith((".html", ".htm")):
                filepath = os.path.join(root, file)
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                # Remplacer www/ dans les attributs href et src (ex: href="www/...", href="../www/...", href="/PROF_BNO_LYASSAMIN/www/...")
                new_content, count = re.subn(r'((?:href|src)\s*=\s*["\'][^"\']*?)www/', r'\1', content, flags=re.IGNORECASE)

                if count > 0:
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    print(f"Corrigé ({count} lien(s)) : {filepath}")
                    modified_files += 1
                    total_replacements += count

    print(f"\n--- Terminé : {total_replacements} lien(s) corrigé(s) dans {modified_files} fichier(s) ---")
    if modified_files > 0:
        print("Ouvrez GitHub Desktop, faites 'Commit to main' puis 'Push origin'.")

if __name__ == "__main__":
    clean_www_in_html()