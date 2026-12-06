import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent

# Images de contenu et d'interface référencées dans page698d.js (dossier images/)
IMAGES_TO_CHECK = [
    "fond-white.png",
    "mat-right.png",
    "bilan.png",
    "imgdgrvzo923276.png",
    "imgzlzebk8703.png",
    "imgfpqvhv24175.png",
    "imgargneh678332.png",
    "imgnzpemc63896.png",
    "imgjquvzl666943.png",
    "imgufesjs419959.png",
    "trame.jpg",
    "enregistrer.jpg",
    "reproduire.jpg",
    "effacer.jpg",
]


def ensure_dir(path: Path) -> Path:
  path.mkdir(parents=True, exist_ok=True)
  return path


def create_qcm_circles(qcm_dir: Path) -> None:
  size = 128
  center = size // 2
  radius = 48

  img0 = Image.new("RGBA", (size, size), (255, 255, 255, 0))
  draw0 = ImageDraw.Draw(img0)
  draw0.ellipse(
      [center - radius, center - radius, center + radius, center + radius],
      outline=(120, 120, 120, 255),
      width=8,
  )
  img0.save(qcm_dir / "ccircle0.png")

  img1 = img0.copy()
  draw1 = ImageDraw.Draw(img1)
  inner_r = 24
  draw1.ellipse(
      [center - inner_r, center - inner_r, center + inner_r, center + inner_r],
      fill=(4, 137, 177, 255),
  )
  img1.save(qcm_dir / "ccircle1.png")


def create_timer_frames(time_dir: Path, total_steps: int = 25) -> None:
  size = 160
  pad = 16
  bbox = [pad, pad, size - pad, size - pad]

  for step in range(total_steps):
    ratio = max(0.0, (total_steps - 1 - step) / (total_steps - 1))
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    draw.arc(bbox, start=0, end=360, fill=(220, 225, 230, 255), width=16)

    if ratio > 0:
      sweep = 360 * ratio
      if ratio > 0.5:
        color = (4, 137, 177, 255)
      elif ratio > 0.2:
        color = (230, 140, 20, 255)
      else:
        color = (210, 45, 45, 255)

      draw.arc(bbox, start=-90, end=-90 + sweep, fill=color, width=16)

    angle_rad = math.radians(-90 + 360 * ratio)
    cx, cy = size / 2, size / 2
    r_mid = (size / 2) - pad
    px = cx + r_mid * math.cos(angle_rad)
    py = cy + r_mid * math.sin(angle_rad)
    draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(40, 40, 40, 255))

    img.save(time_dir / f"timeb{step}.png")


def create_placeholder_for_file(out_path: Path) -> None:
  ext = out_path.suffix.lower()
  stem = out_path.stem

  if stem == "fond-white":
    img = Image.new("RGB", (960, 720), (255, 255, 255))
    img.save(out_path)
    return

  if stem == "mat-right":
    size = 128
    img_btn = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    draw_btn = ImageDraw.Draw(img_btn)
    draw_btn.ellipse([8, 8, size - 8, size - 8], fill=(0, 151, 169, 255))
    draw_btn.line(
        [(36, 66), (56, 86), (94, 44)],
        fill=(255, 255, 255, 255),
        width=12,
    )
    img_btn.save(out_path)
    return

  if stem == "bilan":
    w, h = 240, 180
    img_bilan = Image.new("RGB", (w, h), (255, 255, 255))
    draw_bilan = ImageDraw.Draw(img_bilan)
    draw_bilan.rounded_rectangle(
        [12, 12, w - 12, h - 12],
        radius=16,
        outline=(4, 137, 177),
        width=4,
        fill=(245, 250, 252),
    )
    draw_bilan.rectangle([36, 48, 150, 62], fill=(4, 137, 177))
    draw_bilan.rectangle([36, 82, 190, 94], fill=(160, 175, 185))
    draw_bilan.rectangle([36, 112, 170, 124], fill=(160, 175, 185))
    img_bilan.save(out_path)
    return

  # Placeholder générique pour les autres images manquantes
  w, h = 220, 140
  mode = "RGB" if ext in (".jpg", ".jpeg") else "RGBA"
  bg_color = (248, 250, 252) if mode == "RGB" else (248, 250, 252, 255)
  img = Image.new(mode, (w, h), bg_color)
  draw = ImageDraw.Draw(img)

  draw.rectangle([4, 4, w - 5, h - 5], outline=(4, 137, 177), width=3)
  draw.line([(12, 12), (w - 13, h - 13)], fill=(210, 220, 230), width=2)
  draw.line([(w - 13, 12), (12, h - 13)], fill=(210, 220, 230), width=2)

  label = stem[:18]
  font = ImageFont.load_default()
  draw.text((16, h // 2 - 8), label, fill=(30, 41, 59), font=font)

  if ext in (".jpg", ".jpeg"):
    img.convert("RGB").save(out_path, quality=90)
  else:
    img.save(out_path)


def create_missing_images_placeholders(images_dir: Path) -> None:
  created = []
  skipped = []

  for filename in IMAGES_TO_CHECK:
    target = images_dir / filename
    if target.exists():
      skipped.append(filename)
    else:
      create_placeholder_for_file(target)
      created.append(filename)

  print(f"Créées ({len(created)}) : {', '.join(created) if created else 'aucune'}")
  print(
      f"Déjà présentes ({len(skipped)}) : {', '.join(skipped) if skipped else 'aucune'}"
  )


def main() -> None:
  qcm_dir = ensure_dir(BASE_DIR / "fx" / "qcm")
  time_dir = ensure_dir(BASE_DIR / "fx" / "time")
  images_dir = ensure_dir(BASE_DIR / "images")

  create_qcm_circles(qcm_dir)
  create_timer_frames(time_dir, total_steps=25)
  create_missing_images_placeholders(images_dir)
  print("Terminé.")


if __name__ == "__main__":
  main()