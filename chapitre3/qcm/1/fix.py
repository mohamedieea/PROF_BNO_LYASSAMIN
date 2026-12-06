from pathlib import Path
import shutil

BASE_DIR = Path(__file__).resolve().parent
PNG_DIR = BASE_DIR / "icones_word_png"
IMAGES_DIR = BASE_DIR / "images"

# Correspondance : chemin relatif dans icones_word_png -> fichier cible dans images/
MAPPING = {
    # Question 4 (Annuler la dernière action) + distracteurs
    "01_Commandes_rapides/annuler.png": "imgargneh678332.png",
    "01_Commandes_rapides/retablir.png": "imgnzpemc63896.png",
    "01_Commandes_rapides/enregistrer.png": "imgjquvzl666943.png",
    # Autres emplacements d'illustration du QCM
    "03_Mise_en_forme/gras.png": "imgdgrvzo923276.png",
    "04_Paragraphe/centrer.png": "imgzlzebk8703.png",
    "04_Paragraphe/interligne.png": "imgfpqvhv24175.png",
    "05_Insertion_et_affichage/tableau.png": "imgufesjs419959.png",
}


def main() -> None:
  IMAGES_DIR.mkdir(parents=True, exist_ok=True)
  copied = 0
  missing = 0

  for rel_src, dst_name in MAPPING.items():
    src_path = PNG_DIR / rel_src
    dst_path = IMAGES_DIR / dst_name
    if src_path.exists():
      shutil.copy2(src_path, dst_path)
      print(f"OK : {rel_src} -> images/{dst_name}")
      copied += 1
    else:
      print(f"Manquant : {src_path}")
      missing += 1

  print(f"Terminé : {copied} copiées, {missing} manquantes.")


if __name__ == "__main__":
  main()