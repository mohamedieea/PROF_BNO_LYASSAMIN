import os
import shutil
import json

def switch_prof_bno_to_online():
    print("--- Passage de PROF_BNO_LYASSAMIN en mode en ligne (GitHub Pages) ---")

    # 1. Nettoyer et recréer un dossier www minimal (évite les 90+ Mo dans l'APK)
    if os.path.exists("www"):
        shutil.rmtree("www")
    os.makedirs("www", exist_ok=True)
    
    with open(os.path.join("www", "index.html"), "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html><html><body>Chargement de Prof Bno Lyassamin...</body></html>")
    print("Dossier www/ allégé créé.")

    # 2. Mettre à jour capacitor.config.json avec le lien GitHub Pages
    config = {
        "appId": "com.prof.bnolyassamin",
        "appName": "Prof Bno Lyassamin",
        "webDir": "www",
        "bundledWebRuntime": False,
        "server": {
            "url": "https://mohamedieea.github.io/PROF_BNO_LYASSAMIN/",
            "cleartext": True
        }
    }
    with open("capacitor.config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    print("Fichier capacitor.config.json mis à jour avec l'URL GitHub Pages.")

    # 3. Mettre à jour le workflow GitHub Actions (.github/workflows/build-apk.yml)
    os.makedirs(os.path.join(".github", "workflows"), exist_ok=True)
    workflow_yml = """name: Build Android APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 21
        uses: actions/setup-java@v4
        with:
          java-version: '21'
          distribution: 'temurin'

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '24'

      - name: Prepare minimal www
        run: |
          rm -rf www
          mkdir -p www
          echo "<!DOCTYPE html><html><body>Chargement...</body></html>" > www/index.html

      - name: Install dependencies
        run: npm install --legacy-peer-deps

      - name: Sync Capacitor
        run: |
          if [ ! -d "android" ]; then
            npx cap add android
          fi
          npx cap sync android

      - name: Build Debug APK
        run: |
          cd android
          chmod +x gradlew
          ./gradlew assembleDebug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: app-debug
          path: android/app/build/outputs/apk/debug/app-debug.apk
"""
    workflow_path = os.path.join(".github", "workflows", "build-apk.yml")
    with open(workflow_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(workflow_yml)
    print(f"Workflow GitHub Actions mis à jour : {workflow_path}")

    print("\n--- Terminé avec succès ! ---")
    print("Ouvrez GitHub Desktop, faites 'Commit to main' puis 'Push origin'.")

if __name__ == "__main__":
    switch_prof_bno_to_online()