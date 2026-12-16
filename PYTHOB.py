from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
WWW_DIR = ROOT / "www"
SE_DIR = WWW_DIR / "systeme_exploitation"
IMG_DIR = SE_DIR / "img"
INDEX_FILE = ROOT / "index.html"

PASTEL_STYLE = """<style id="theme-pastel-complet">
    :root {
      --pastel-bg: #f4f7fb;
      --pastel-surface: #ffffff;
      --pastel-header: #dbeafe;
      --pastel-menu-bg: #eef2ff;
      --pastel-menu-hover: #dbeafe;
      --pastel-border: #cbd5e1;
      --pastel-text: #1e293b;
      --pastel-link: #1d4ed8;
      --active-green-bg: #16a34a;
      --active-green-hover: #15803d;
      --active-green-text: #ffffff;
      --active-green-border: #14532d;
    }

    body,
    .container,
    .content,
    .main,
    main,
    section,
    article {
      background-color: var(--pastel-bg) !important;
      color: var(--pastel-text) !important;
      font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif !important;
    }

    header,
    nav,
    .header,
    .banner,
    .navbar,
    .menu,
    .dropdown,
    .dropdown-menu,
    .dropdown-content,
    ul ul,
    [class*="menu"],
    [class*="nav"],
    [class*="header"],
    [class*="banner"],
    [class*="dropdown"] {
      background-color: var(--pastel-menu-bg) !important;
      background-image: none !important;
      color: var(--pastel-text) !important;
      border-color: var(--pastel-border) !important;
    }

    a,
    nav a,
    .menu a,
    .dropdown a,
    .dropdown-content a,
    li a {
      color: var(--pastel-text) !important;
      background-color: transparent !important;
    }

    a:hover,
    nav a:hover,
    .menu a:hover,
    .dropdown a:hover,
    .dropdown-content a:hover,
    li a:hover {
      background-color: var(--pastel-menu-hover) !important;
      color: #0f172a !important;
    }

    /* Couleur verte pour la page active dans le menu */
    nav ul li a.active-page,
    nav ul.sous li a.active-page,
    .sous a.active-page,
    a.active-page {
      background-color: var(--active-green-bg) !important;
      color: var(--active-green-text) !important;
      font-weight: 800 !important;
      border-left: 5px solid var(--active-green-border) !important;
      border-radius: 4px;
    }

    nav ul li a.active-page:hover,
    nav ul.sous li a.active-page:hover,
    .sous a.active-page:hover,
    a.active-page:hover {
      background-color: var(--active-green-hover) !important;
      color: var(--active-green-text) !important;
    }

    .titre-section {
      display: block;
      font-size: 1.25em;
      font-weight: 800 !important;
      color: #1e3a8a !important;
      background-color: #dbeafe;
      border-left: 6px solid #1d4ed8;
      padding: 7px 14px;
      margin: 20px 0 12px 0;
      border-radius: 4px;
    }

    .sous-titre-bloc {
      display: inline-block;
      font-size: 1.06em;
      font-weight: 700 !important;
      color: #1e3a8a !important;
      margin-top: 8px;
      margin-bottom: 6px;
    }

    table, tr, td, th, .box, .cadre, .encadre {
      border-color: var(--pastel-border) !important;
    }

    .sommaire-tableau {
      width: 100%;
      background-color: var(--pastel-surface);
      border: 1px solid var(--pastel-border);
      border-left: 5px solid #1d4ed8;
      border-radius: 6px;
      border-collapse: collapse;
      margin: 12px 0 18px 0;
      box-shadow: 0 2px 5px rgba(0, 0, 0, 0.04);
    }

    .sommaire-tableau td {
      width: 50%;
      vertical-align: top;
      padding: 10px 16px;
      border: none !important;
    }

    .sommaire-tableau td:first-child {
      border-right: 1px dashed var(--pastel-border) !important;
    }

    .sommaire-tableau ul {
      list-style-type: none;
      margin: 0;
      padding: 0;
    }

    .sommaire-tableau li {
      margin: 6px 0;
      font-weight: 700;
      font-size: 0.98em;
    }

    .sommaire-tableau a {
      color: #1d4ed8 !important;
      text-decoration: none;
    }

    .sommaire-tableau a:hover {
      text-decoration: underline;
    }

    .fiche-box {
      background-color: var(--pastel-surface);
      border: 1px solid var(--pastel-border);
      border-left: 4px solid #1d4ed8;
      border-radius: 6px;
      padding: 12px 16px;
      margin: 10px 0;
    }

    .bloc-accent {
      background-color: #eef6ff !important;
      border: 1.5px solid #93c5fd !important;
      border-left: 6px solid #2563eb !important;
      border-radius: 8px;
      padding: 12px 16px;
      margin: 12px 0 16px 0;
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.07);
    }

    .grille-2-col {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14px;
      margin: 10px 0;
      align-items: start;
    }

    .grille-3-col {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin: 10px 0;
      align-items: start;
    }

    @media (max-width: 820px) {
      .grille-2-col, .grille-3-col {
        grid-template-columns: 1fr;
      }
    }

    .carte-visuelle {
      background: #ffffff;
      border: 1px solid var(--pastel-border);
      border-radius: 6px;
      padding: 10px;
      text-align: center;
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
    }

    .carte-visuelle img {
      width: 100%;
      max-height: 215px;
      object-fit: contain;
      border-radius: 4px;
      cursor: zoom-in;
      transition: transform 0.15s ease;
    }

    .carte-visuelle img:hover {
      transform: scale(1.02);
    }

    .carte-visuelle .legende-img {
      font-size: 0.86em;
      color: #334155;
      margin-top: 6px;
      font-weight: 600;
    }

    .tp-image-box {
      text-align: center;
      margin: 6px 0;
    }

    .tp-image-box img {
      width: 100%;
      max-width: 500px;
      max-height: 270px;
      object-fit: contain;
      border-radius: 6px;
      border: 1px solid var(--pastel-border);
      background: #ffffff;
      cursor: zoom-in;
    }

    .tp-image-box .legende-img {
      font-size: 0.85em;
      color: #475569;
      margin-top: 4px;
      font-style: italic;
    }

    #lightbox-overlay {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.88);
      z-index: 9999;
      justify-content: center;
      align-items: center;
      padding: 20px;
      cursor: zoom-out;
    }

    #lightbox-overlay.active {
      display: flex;
    }

    #lightbox-overlay img {
      max-width: 94vw;
      max-height: 90vh;
      border-radius: 8px;
      background: #ffffff;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    }

    .schema-traitement {
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0;
      text-align: center;
      background-color: var(--pastel-surface);
    }

    .schema-traitement th, .schema-traitement td {
      border: 1px solid var(--pastel-border);
      padding: 8px 12px;
    }

    .schema-traitement th {
      background-color: var(--pastel-header);
      color: #1e3a8a !important;
    }

    .liste-cours {
      margin: 6px 0 10px 22px;
      line-height: 1.6;
    }

    .toggle-corrige-btn {
      display: inline-block;
      margin-top: 8px;
      padding: 7px 14px;
      border: none;
      border-radius: 6px;
      background-color: #1d4ed8;
      color: #ffffff !important;
      font-weight: 700;
      font-size: 0.92em;
      cursor: pointer;
    }

    .toggle-corrige-btn:hover {
      background-color: #1e40af;
    }

    .corrige-box {
      display: none;
      margin-top: 10px;
      padding: 12px 15px;
      background-color: #ecfdf5 !important;
      border: 1px solid #6ee7b7 !important;
      border-left: 5px solid #059669 !important;
      border-radius: 6px;
      color: #064e3b !important;
    }

    .corrige-box.visible {
      display: block;
    }

    .page-wrapper {
      max-width: 1120px;
      margin: 0 auto;
      padding: 0 14px 28px 14px;
    }

    code {
      background: #e2e8f0;
      color: #0f172a;
      padding: 1px 5px;
      border-radius: 4px;
      font-weight: 600;
    }
  </style>"""

INTERACTIVE_SCRIPT = """<div id="lightbox-overlay" title="Cliquer pour fermer">
    <img id="lightbox-img" src="" alt="Agrandissement">
  </div>
  <script>
    document.querySelectorAll(".toggle-corrige-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetId = btn.getAttribute("data-target");
        const box = document.getElementById(targetId);
        if (!box) return;
        const isShown = box.classList.toggle("visible");
        btn.textContent = isShown ? "Masquer le corrigé" : "Afficher le corrigé";
      });
    });

    const overlay = document.getElementById("lightbox-overlay");
    const overlayImg = document.getElementById("lightbox-img");
    document.querySelectorAll(".zoomable").forEach((img) => {
      img.addEventListener("click", () => {
        overlayImg.src = img.src;
        overlayImg.alt = img.alt || "Image agrandie";
        overlay.classList.add("active");
      });
    });
    if (overlay) {
      overlay.addEventListener("click", () => {
        overlay.classList.remove("active");
      });
    }
  </script>"""

MENU_ITEMS = [
    ("seance1_notions_roles.html", "Séance 1 (1h) — Notions, historique Windows &amp; TP1"),
    ("seance2_explorateur_windows.html", "Séance 2 (1h) — Fenêtres, barre des tâches, Explorateur &amp; TP2"),
    ("seance3_dossiers_fichiers.html", "Séance 3 (1h) — Notion de dossier et de fichier &amp; TP3"),
    ("seance4_operations_fichiers.html", "Séance 4 (1h) — Opérations sur dossiers et fichiers &amp; TP4"),
    ("seance5_gestion_bureau.html", "Séance 5 (1h) — La gestion du Bureau &amp; TP5"),
    ("seance6_evaluation.html", "Séance 6 (1h) — Évaluation"),
]


def render_menu_seances(current_file: str) -> str:
    lines = ['                  <ul class="sous">']
    for href, label in MENU_ITEMS:
        active_class = ' class="active-page"' if href == current_file else ""
        lines.append(f'                    <li><a href="{href}"{active_class}>{label}</a></li>')
    lines.append("                  </ul>")
    return "\n".join(lines)


PAGES = [
    {
        "file": "seance1_notions_roles.html",
        "title": "Séance 1 (1h) — Notions, rôles, composants, historique de Windows et TP1 (Bureau)",
        "pdf_href": "../ch1cours/seance1_se.pdf",
        "prev": None,
        "next": "seance2_explorateur_windows.html",
        "toc_left": [
            ("#def-roles", "1- Définition, rôles et composants d'un SE"),
            ("#historique-win", "2- Historique de Microsoft Windows"),
        ],
        "toc_right": [
            ("#bureau-icones", "3- Environnement Windows : Bureau et icônes"),
            ("#tp1-bureau", "TP1 : Identifier les éléments du Bureau"),
        ],
        "body": """
<div id="def-roles" class="titre-section">1- Définition, rôles et composants d'un Système d'Exploitation (SE)</div>
<div class="bloc-accent">
  <p>Un <strong class="mot">système d'exploitation</strong> (<em>Operating System</em> / <strong>OS</strong>) est un logiciel de base qui gère les ressources matérielles et logicielles d'un ordinateur et assure l'interface entre l'utilisateur, les applications et le matériel.</p>
  <div class="grille-2-col">
    <div>
      <span class="sous-titre-bloc">Rôles principaux :</span>
      <ul class="liste-cours">
        <li>Démarrage du système et chargement des services.</li>
        <li>Gestion du processeur (CPU) et de la mémoire vive (RAM).</li>
        <li>Gestion des périphériques via les pilotes (<em>drivers</em>).</li>
        <li>Gestion des fichiers, des dossiers et de la sécurité.</li>
      </ul>
    </div>
    <div>
      <span class="sous-titre-bloc">Composants et exemples :</span>
      <ul class="liste-cours">
        <li><strong>Noyau (Kernel) :</strong> cœur du SE gérant les ressources matérielles.</li>
        <li><strong>Interface graphique (GUI) :</strong> fenêtres, icônes, menus (Windows, macOS).</li>
        <li><strong>Ligne de commande (CLI) :</strong> commandes textuelles (MS-DOS, Terminal).</li>
        <li><strong>Exemples :</strong> Windows, Linux, macOS, Android, iOS.</li>
      </ul>
    </div>
  </div>
</div>

<div id="historique-win" class="titre-section">2- Historique de Microsoft Windows</div>
<div class="fiche-box">
  <table class="schema-traitement">
    <tr>
      <th>Version / Système</th>
      <th>Année</th>
      <th>Évolution principale</th>
    </tr>
    <tr>
      <td><strong>MS-DOS</strong></td>
      <td>1981</td>
      <td>Système en ligne de commande (mode texte).</td>
    </tr>
    <tr>
      <td><strong>Windows 1.0 / 3.x</strong></td>
      <td>1985–1992</td>
      <td>Premières interfaces graphiques à fenêtres sur PC.</td>
    </tr>
    <tr>
      <td><strong>Windows 95 / 98 / XP</strong></td>
      <td>1995–2001</td>
      <td>Arrivée du menu <em>Démarrer</em>, de la <em>barre des tâches</em> et de la <em>Corbeille</em>.</td>
    </tr>
    <tr>
      <td><strong>Windows 7 / 8 / 10 / 11</strong></td>
      <td>2009–2021</td>
      <td>Interfaces modernes, recherche rapide, sécurité et multitâche avancé.</td>
    </tr>
  </table>
</div>

<div id="bureau-icones" class="titre-section">3- Environnement Windows : le Bureau et les icônes</div>
<div class="fiche-box">
  <p><strong class="mot">Le Bureau</strong> est l'écran d'accueil affiché après le démarrage. Il rassemble le fond d'écran, les <strong>icônes</strong> (programmes, dossiers, fichiers, <strong>raccourcis</strong> repérés par une flèche, et la <strong>Corbeille</strong>) ainsi que la barre des tâches. <em>(Cliquez sur une image pour l'agrandir)</em></p>
  <div class="grille-2-col">
    <div class="carte-visuelle">
      <img src="img/bureau2.png" class="zoomable" alt="Environnement Windows et Bureau">
      <div class="legende-img">Fig. 1 — Le Bureau Windows</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/icones.png" class="zoomable" alt="Les icônes et la Corbeille">
      <div class="legende-img">Fig. 2 — Types d'icônes, raccourcis et Corbeille</div>
    </div>
  </div>
</div>

<div id="tp1-bureau" class="titre-section">TP1 : Identifier les éléments du Bureau Windows</div>
<div class="bloc-accent">
  <div class="grille-2-col">
    <div class="tp-image-box">
      <img src="img/bureau.jpg" class="zoomable" alt="TP1 - Bureau numéroté de 1 à 8">
      <div class="legende-img">Cliquez sur l'image pour zoomer (éléments 1 à 8)</div>
    </div>
    <div>
      <p>Observez la capture du Bureau et nommez les éléments numérotés de <strong>1</strong> à <strong>8</strong> :</p>
      <ol class="liste-cours">
        <li><strong>1 :</strong> .................... &nbsp;|&nbsp; <strong>2 :</strong> ....................</li>
        <li><strong>3 :</strong> .................... &nbsp;|&nbsp; <strong>4 :</strong> ....................</li>
        <li><strong>5 :</strong> .................... &nbsp;|&nbsp; <strong>6 :</strong> ....................</li>
        <li><strong>7 :</strong> .................... &nbsp;|&nbsp; <strong>8 :</strong> ....................</li>
      </ol>
      <button type="button" class="toggle-corrige-btn" data-target="corrige-tp1">Afficher le corrigé</button>
      <div id="corrige-tp1" class="corrige-box">
        <strong>Corrigé — TP1 :</strong>
        <ul class="liste-cours">
          <li><strong>1 :</strong> Icônes du Bureau &nbsp;|&nbsp; <strong>2 :</strong> Fond d'écran (arrière-plan)</li>
          <li><strong>3 :</strong> Barre des tâches &nbsp;|&nbsp; <strong>4 :</strong> Bouton Démarrer</li>
          <li><strong>5 :</strong> Barre de recherche &nbsp;|&nbsp; <strong>6 :</strong> Icônes des applications</li>
          <li><strong>7 :</strong> Zone de notification &nbsp;|&nbsp; <strong>8 :</strong> Horloge et date</li>
        </ul>
      </div>
    </div>
  </div>
</div>
""",
    },
    {
        "file": "seance2_explorateur_windows.html",
        "title": "Séance 2 (1h) — Fenêtres, barre des tâches, Explorateur Windows et TP2",
        "pdf_href": "../ch1cours/seance2_explorateur.pdf",
        "prev": "seance1_notions_roles.html",
        "next": "seance3_dossiers_fichiers.html",
        "toc_left": [
            ("#fenetres-win", "1- Les fenêtres Windows"),
            ("#barre-demarrer", "2- Barre des tâches et menu Démarrer"),
        ],
        "toc_right": [
            ("#explorateur-win", "3- Notion de l'Explorateur Windows"),
            ("#tp2-explorateur", "TP2 : Identifier l'Explorateur Windows"),
        ],
        "body": """
<div id="fenetres-win" class="titre-section">1- Les fenêtres Windows</div>
<div class="fiche-box">
  <p>Une <strong class="mot">fenêtre</strong> est un cadre rectangulaire permettant d'utiliser un programme ou d'afficher un dossier. En haut à droite se trouvent les boutons <strong>Réduire</strong> (<code>—</code>), <strong>Agrandir / Niveau inférieur</strong> (<code>□</code>) et <strong>Fermer</strong> (<code>×</code>).</p>
  <div class="grille-2-col">
    <div class="carte-visuelle">
      <img src="img/Fentre2.png" class="zoomable" alt="Boutons de contrôle d'une fenêtre">
      <div class="legende-img">Fig. 1 — Réduire, agrandir et fermer une fenêtre</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/SEQUENCE 1.png" class="zoomable" alt="Fenêtres ouvertes et barre des tâches">
      <div class="legende-img">Fig. 2 — Fenêtres ouvertes et repère dans la barre des tâches</div>
    </div>
  </div>
</div>

<div id="barre-demarrer" class="titre-section">2- La barre des tâches et le menu Démarrer</div>
<div class="fiche-box">
  <p>La <strong class="mot">barre des tâches</strong> permet de lancer des logiciels et de basculer entre les fenêtres ouvertes. Le <strong class="mot">menu Démarrer</strong> affiche la liste des programmes installés, les vignettes d'accès rapide, la session utilisateur et le bouton Marche/Arrêt.</p>
  <div class="grille-2-col">
    <div class="carte-visuelle">
      <img src="img/barre1.png" class="zoomable" alt="Composition de la barre des tâches">
      <div class="legende-img">Fig. 3 — Zones de la barre des tâches</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/barre2.png" class="zoomable" alt="Applications ouvertes dans la barre des tâches">
      <div class="legende-img">Fig. 4 — Programmes ouverts dans la barre des tâches</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/demarrerw10.png" class="zoomable" alt="Menu Démarrer Windows 8 et 10">
      <div class="legende-img">Fig. 5 — Menu Démarrer (Windows 8 / 10)</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/demarrer.png" class="zoomable" alt="Menu Démarrer Windows 11">
      <div class="legende-img">Fig. 6 — Menu Démarrer (Windows 11)</div>
    </div>
  </div>
</div>

<div id="explorateur-win" class="titre-section">3- Notion de l'Explorateur Windows</div>
<div class="bloc-accent">
  <p>L'<strong class="mot">Explorateur Windows</strong> (raccourci clavier <code>Win + E</code>) est le gestionnaire de fichiers de Windows. Il permet d'explorer l'arborescence des unités de stockage (disques locaux, clé USB), d'ouvrir les dossiers et d'organiser les fichiers.</p>
</div>

<div id="tp2-explorateur" class="titre-section">TP2 : Identifier les éléments de l'Explorateur Windows</div>
<div class="fiche-box">
  <div class="grille-2-col">
    <div class="tp-image-box">
      <img src="img/ExplorateurW.png" class="zoomable" alt="TP2 - Explorateur Windows numéroté">
      <div class="legende-img">Cliquez pour agrandir la fenêtre de l'Explorateur (1 à 12)</div>
    </div>
    <div>
      <p>Associez chaque numéro de <strong>1</strong> à <strong>12</strong> à l'élément correspondant de l'Explorateur Windows :</p>
      <ul class="liste-cours">
        <li><strong>1, 2, 3 :</strong> Boutons de contrôle de la fenêtre</li>
        <li><strong>4, 5, 6, 7 :</strong> Barre d'adresse, Précédent, Suivant, Recherche</li>
        <li><strong>8, 9, 10, 11, 12 :</strong> Barre de menus, ascenseur, volets gauche/droit, barre d'état</li>
      </ul>
      <button type="button" class="toggle-corrige-btn" data-target="corrige-tp2">Afficher le corrigé</button>
      <div id="corrige-tp2" class="corrige-box">
        <strong>Corrigé — TP2 :</strong>
        <p><strong>1 :</strong> Réduire • <strong>2 :</strong> Agrandir / Niveau inférieur • <strong>3 :</strong> Fermer • <strong>4 :</strong> Barre d'adresse • <strong>5 :</strong> Précédent • <strong>6 :</strong> Suivant • <strong>7 :</strong> Zone de recherche • <strong>8 :</strong> Barre de menus / commandes • <strong>9 :</strong> Ascenseur (barre de défilement) • <strong>10 :</strong> Volet de navigation (arborescence) • <strong>11 :</strong> Zone d'affichage (contenu) • <strong>12 :</strong> Barre d'état.</p>
      </div>
    </div>
  </div>
</div>
""",
    },
    {
        "file": "seance3_dossiers_fichiers.html",
        "title": "Séance 3 (1h) — Notion de dossier, notion de fichier et TP3 (Créer la structure)",
        "pdf_href": "../ch1cours/seance3_dossiers_fichiers.pdf",
        "prev": "seance2_explorateur_windows.html",
        "next": "seance4_operations_fichiers.html",
        "toc_left": [
            ("#notion-dossier-fichier", "1- Notion de dossier et notion de fichier"),
            ("#extensions-chemin", "2- Extensions des fichiers et chemin d'accès"),
        ],
        "toc_right": [
            ("#tp3-structure", "TP3 : Créer la structure arborescente"),
        ],
        "body": """
<div id="notion-dossier-fichier" class="titre-section">1- Notion de dossier et notion de fichier</div>
<div class="fiche-box">
  <div class="grille-3-col">
    <div>
      <span class="sous-titre-bloc">Définitions essentielles :</span>
      <ul class="liste-cours">
        <li><strong>Dossier (Répertoire) :</strong> espace de classement permettant de regrouper des fichiers et d'autres sous-dossiers.</li>
        <li><strong>Fichier :</strong> ensemble d'informations numériques enregistré sur un support de stockage (texte, image, son, vidéo, programme).</li>
        <li><strong>Arborescence :</strong> organisation hiérarchique des dossiers et fichiers depuis la racine d'un lecteur.</li>
      </ul>
    </div>
    <div class="carte-visuelle">
      <img src="img/image4.jpg" class="zoomable" alt="Illustration des dossiers">
      <div class="legende-img">Fig. 1 — Les dossiers de classement</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/image35.png" class="zoomable" alt="Exemple d'arborescence">
      <div class="legende-img">Fig. 2 — Exemple d'arborescence</div>
    </div>
  </div>
</div>

<div id="extensions-chemin" class="titre-section">2- Désignation d'un fichier, extensions et chemin d'accès</div>
<div class="bloc-accent">
  <p>Un fichier est désigné par un <strong>nom</strong> suivi d'un point et d'une <strong>extension</strong> (3 ou 4 lettres indiquant le type du fichier) : <code>Nom_du_fichier.extension</code>.</p>
  <table class="schema-traitement">
    <tr>
      <th>Type de fichier</th>
      <th>Extensions courantes</th>
      <th>Exemples (voir Fig. 2)</th>
    </tr>
    <tr>
      <td>Document texte / bureautique</td>
      <td><code>.txt</code>, <code>.doc</code>, <code>.docx</code>, <code>.pdf</code>, <code>.xlsx</code></td>
      <td><code>Texte1.txt</code>, <code>cours.doc</code>, <code>Facteur.xlsx</code></td>
    </tr>
    <tr>
      <td>Image</td>
      <td><code>.jpg</code>, <code>.png</code>, <code>.bmp</code>, <code>.gif</code></td>
      <td><code>photo1.jpg</code>, <code>dessin1.bmp</code></td>
    </tr>
    <tr>
      <td>Audio / Vidéo / Exécutable</td>
      <td><code>.mp3</code>, <code>.mp4</code>, <code>.exe</code>, <code>.zip</code></td>
      <td><code>ghiwan.mp3</code></td>
    </tr>
  </table>
  <p><strong>Chemin d'accès :</strong> suite des dossiers traversés depuis la racine jusqu'au fichier. Exemple : <code>C:\\MODULE 1\\COURS\\2008\\Texte1.txt</code>.</p>
</div>

<div id="tp3-structure" class="titre-section">TP3 : Créer la structure arborescente</div>
<div class="fiche-box">
  <div class="grille-2-col">
    <div class="tp-image-box">
      <img src="img/image35.png" class="zoomable" alt="TP3 - Structure à créer">
      <div class="legende-img">Structure arborescente à créer (cliquer pour zoomer)</div>
    </div>
    <div>
      <p><strong>Travail demandé :</strong></p>
      <ol class="liste-cours">
        <li>Sur le Bureau (ou dans <code>Documents</code>), créez le dossier principal <code>MODULE 1</code>.</li>
        <li>À l'intérieur de <code>MODULE 1</code>, créez les trois sous-dossiers : <code>EXERCICE</code>, <code>COURS</code> et <code>PHOTOS</code>.</li>
        <li>Dans <code>COURS</code>, créez les sous-dossiers <code>2007</code>, <code>2008</code> et <code>2009</code>.</li>
        <li>Créez les fichiers correspondants dans chaque dossier (<code>Facteur.xlsx</code> dans <code>2007</code>, <code>Texte1.txt</code> dans <code>2008</code>, <code>cours.doc</code> et <code>ghiwan.mp3</code> dans <code>2009</code>, <code>photo1.jpg</code> et <code>dessin1.bmp</code> dans <code>PHOTOS</code>).</li>
      </ol>
      <button type="button" class="toggle-corrige-btn" data-target="corrige-tp3">Afficher le corrigé</button>
      <div id="corrige-tp3" class="corrige-box">
        <strong>Corrigé — TP3 :</strong>
        <ul class="liste-cours">
          <li><strong>Créer un dossier :</strong> Clic droit dans la zone vide → <em>Nouveau</em> → <em>Dossier</em>, saisir le nom (ex. <code>MODULE 1</code>) puis appuyer sur <code>Entrée</code>.</li>
          <li><strong>Ouvrir un dossier :</strong> Double-cliquer sur le dossier avant de créer ses sous-dossiers.</li>
          <li><strong>Vérification du chemin :</strong> La barre d'adresse doit afficher <code>... &gt; MODULE 1 &gt; COURS &gt; 2009</code> lorsque vous êtes dans <code>2009</code>.</li>
        </ul>
      </div>
    </div>
  </div>
</div>
""",
    },
    {
        "file": "seance4_operations_fichiers.html",
        "title": "Séance 4 (1h) — Opérations sur les dossiers et les fichiers + TP4",
        "pdf_href": "../ch1cours/seance4_operations.pdf",
        "prev": "seance3_dossiers_fichiers.html",
        "next": "seance5_gestion_bureau.html",
        "toc_left": [
            ("#creation-selection", "1- Création, sélection et renommage"),
            ("#copie-deplacement", "2- Copie, déplacement et raccourci"),
        ],
        "toc_right": [
            ("#suppression-corbeille", "3- Suppression et restauration (Corbeille)"),
            ("#tp4-operations", "TP4 : Manipulation des dossiers et fichiers"),
        ],
        "body": """
<div id="creation-selection" class="titre-section">1- Création, sélection et renommage</div>
<div class="fiche-box">
  <ul class="liste-cours">
    <li><strong>Créer un dossier ou un fichier :</strong> clic droit → <em>Nouveau</em> → <em>Dossier</em> (ou type de fichier), taper le nom et valider par <code>Entrée</code>.</li>
    <li><strong>Sélectionner des éléments :</strong>
      <ul class="liste-cours">
        <li>Un seul élément : clic gauche sur l'élément.</li>
        <li>Plusieurs éléments contigus (qui se suivent) : cliquer sur le premier, maintenir <code>Shift (Maj)</code> et cliquer sur le dernier.</li>
        <li>Plusieurs éléments non contigus (séparés) : maintenir <code>Ctrl</code> et cliquer sur chaque élément.</li>
        <li>Tous les éléments du dossier : <code>Ctrl + A</code>.</li>
      </ul>
    </li>
    <li><strong>Renommer :</strong> sélectionner l'élément → clic droit → <em>Renommer</em> (ou touche <code>F2</code>), saisir le nouveau nom et valider. <em>(Caractères interdits : <code>\\ / : * ? " &lt; &gt; |</code>)</em>.</li>
  </ul>
</div>

<div id="copie-deplacement" class="titre-section">2- Copie, déplacement et création de raccourci</div>
<div class="bloc-accent">
  <table class="schema-traitement">
    <tr>
      <th>Opération</th>
      <th>Raccourci clavier</th>
      <th>Effet</th>
    </tr>
    <tr>
      <td><strong>Copier</strong></td>
      <td><code>Ctrl + C</code> puis <code>Ctrl + V</code></td>
      <td>Duplique l'élément dans le dossier de destination tout en conservant l'original.</td>
    </tr>
    <tr>
      <td><strong>Déplacer (Couper)</strong></td>
      <td><code>Ctrl + X</code> puis <code>Ctrl + V</code></td>
      <td>Transfère l'élément vers la destination et le retire de son emplacement d'origine.</td>
    </tr>
    <tr>
      <td><strong>Créer un raccourci</strong></td>
      <td>Clic droit → <em>Créer un raccourci</em></td>
      <td>Crée un lien rapide vers un fichier, dossier ou programme sans dupliquer son contenu.</td>
    </tr>
  </table>
</div>

<div id="suppression-corbeille" class="titre-section">3- Suppression et restauration via la Corbeille</div>
<div class="fiche-box">
  <ul class="liste-cours">
    <li><strong>Supprimer vers la Corbeille :</strong> sélectionner l'élément et appuyer sur <code>Suppr</code> (ou clic droit → <em>Supprimer</em>).</li>
    <li><strong>Restaurer un élément :</strong> ouvrir la <strong>Corbeille</strong>, faire un clic droit sur l'élément et choisir <em>Restaurer</em> (il revient à son emplacement d'origine).</li>
    <li><strong>Suppression définitive :</strong> clic droit sur la <strong>Corbeille</strong> → <em>Vider la corbeille</em> (ou <code>Shift + Suppr</code>).</li>
  </ul>
</div>

<div id="tp4-operations" class="titre-section">TP4 : Opérations sur les dossiers et les fichiers</div>
<div class="bloc-accent">
  <div class="grille-2-col">
    <div class="tp-image-box">
      <img src="img/image35.png" class="zoomable" alt="TP4 - Base de travail">
      <div class="legende-img">Arborescence de départ (cliquer pour zoomer)</div>
    </div>
    <div>
      <p>À partir de la structure <code>MODULE 1</code> créée au TP3 :</p>
      <ol class="liste-cours">
        <li><strong>Copier</strong> (dupliquer) le fichier <code>Texte1.txt</code> (depuis <code>2008</code>) vers le dossier <code>EXERCICE</code>.</li>
        <li><strong>Déplacer</strong> le fichier <code>ghiwan.mp3</code> (depuis <code>2009</code>) vers le dossier <code>EXERCICE</code>.</li>
        <li><strong>Renommer</strong> <code>photo1.jpg</code> (dans <code>PHOTOS</code>) en <code>paysage.jpg</code>.</li>
        <li><strong>Supprimer</strong> <code>dessin1.bmp</code> vers la Corbeille, puis le <strong>restaurer</strong>.</li>
      </ol>
      <button type="button" class="toggle-corrige-btn" data-target="corrige-tp4">Afficher le corrigé</button>
    </div>
  </div>
  <div id="corrige-tp4" class="corrige-box">
    <div class="grille-2-col">
      <div class="tp-image-box">
        <img src="img/TP3.png" class="zoomable" alt="Corrigé TP4 - Arborescence résultat">
        <div class="legende-img">Résultat obtenu après les opérations (cliquer pour agrandir)</div>
      </div>
      <div>
        <strong>Corrigé — TP4 :</strong>
        <ul class="liste-cours">
          <li><strong>Copie (duplication) :</strong> <code>Texte1.txt</code> reste dans <code>2008</code> et une copie est créée dans <code>EXERCICE</code> (<code>Ctrl + C</code> puis <code>Ctrl + V</code>).</li>
          <li><strong>Déplacement :</strong> <code>ghiwan.mp3</code> est déplacé de <code>2009</code> vers <code>EXERCICE</code> (<code>Ctrl + X</code> puis <code>Ctrl + V</code>).</li>
          <li><strong>Renommage :</strong> clic droit sur <code>photo1.jpg</code> → <em>Renommer</em> (ou <code>F2</code>) → <code>paysage.jpg</code>.</li>
          <li><strong>Suppression &amp; restauration :</strong> <code>Suppr</code> envoie vers la <em>Corbeille</em>, puis clic droit → <em>Restaurer</em> ramène le fichier à sa place.</li>
        </ul>
      </div>
    </div>
  </div>
</div>
""",
    },
    {
        "file": "seance5_gestion_bureau.html",
        "title": "Séance 5 (1h) — La gestion du Bureau et TP5",
        "pdf_href": "../ch1cours/seance5_gestion_bureau.pdf",
        "prev": "seance4_operations_fichiers.html",
        "next": "seance6_evaluation.html",
        "toc_left": [
            ("#personnalisation-bureau", "1- Personnalisation, thème et écran de veille"),
            ("#affichage-taches", "2- Icônes du Bureau et barre des tâches"),
        ],
        "toc_right": [
            ("#raccourcis-paint", "3- Raccourcis et atelier dessin (Paint)"),
            ("#tp5-bureau", "TP5 : Gestion du Bureau & Atelier Paint"),
        ],
        "body": """
<div id="personnalisation-bureau" class="titre-section">1- Personnalisation, thème et écran de veille</div>
<div class="fiche-box">
  <ul class="liste-cours">
    <li><strong>Thème et arrière-plan :</strong> clic droit sur le Bureau → <em>Personnaliser</em> → choisir un thème (ex. <em>Thème Nature</em>) ou modifier l'arrière-plan (image, couleur unie, diaporama).</li>
    <li><strong>Écran de veille :</strong> dans <em>Personnaliser → Écran de verrouillage → Paramètres de l'écran de veille</em>, choisir par exemple <strong>Texte 3D</strong> (avec votre prénom/nom) et régler le délai d'attente (ex. 1 minute ou 10 secondes pour test).</li>
  </ul>
</div>

<div id="affichage-taches" class="titre-section">2- Affichage, tri des icônes et barre des tâches</div>
<div class="bloc-accent">
  <ul class="liste-cours">
    <li><strong>Afficher / Masquer les icônes :</strong> clic droit sur le Bureau → <em>Affichage</em> → cocher ou décocher <em>Afficher les éléments du Bureau</em>.</li>
    <li><strong>Trier les icônes :</strong> clic droit sur le Bureau → <em>Trier par</em> → <strong>Nom</strong>, <strong>Taille</strong>, <strong>Type d'élément</strong> ou <strong>Date de modification / création</strong>.</li>
    <li><strong>Barre des tâches :</strong> clic droit sur la barre des tâches (ou <em>Paramètres de la barre des tâches</em>) pour la <strong>verrouiller</strong>, la <strong>masquer automatiquement</strong> ou ajuster sa position/comportement.</li>
  </ul>
</div>

<div id="raccourcis-paint" class="titre-section">3- Création de raccourcis et dessin avec Paint</div>
<div class="fiche-box">
  <ul class="liste-cours">
    <li><strong>Créer un raccourci :</strong> clic droit sur le Bureau → <em>Nouveau → Raccourci</em> → indiquer l'emplacement (ex. lecteur <code>D:</code> ou application <code>Paint</code>), nommer le raccourci et cliquer sur <em>Terminer</em>.</li>
    <li><strong>Atelier Paint :</strong> ouvrir <strong>Paint</strong> (via le menu Démarrer / Accessoires), utiliser les outils de formes (<em>Ligne, Courbe, Ovale, Rectangle arrondi</em>), de couleur (<em>Remplissage</em>), de <em>Crayon</em> et de <em>Texte</em>, puis enregistrer dans <strong>Mes images</strong> (<em>Images</em> / <em>Mes documents</em>).</li>
  </ul>
</div>

<div id="tp5-bureau" class="titre-section">TP5 : Gestion du Bureau &amp; Atelier Paint (Modèles améliorés)</div>
<div class="bloc-accent">
  <p><strong>Partie A — Raccourcis, icônes, barre des tâches et personnalisation :</strong></p>
  <ol class="liste-cours">
    <li><strong>Raccourcis sur le Bureau :</strong> clic droit sur le Bureau → <em>Nouveau → Raccourci</em> pour créer un raccourci vers le <strong>lecteur D:</strong> puis un raccourci vers l'application <strong>Paint</strong>.</li>
    <li><strong>Affichage et tri :</strong> testez <em>Affichage → Masquer les éléments du Bureau</em> puis <em>Afficher les éléments du Bureau</em> ; triez ensuite les icônes par <strong>Nom</strong>, <strong>Taille</strong>, <strong>Type</strong> et <strong>Date</strong>.</li>
    <li><strong>Barre des tâches :</strong> configurez le <strong>verrouillage</strong>, le <strong>masquage automatique</strong> et l'emplacement/comportement de la barre des tâches.</li>
    <li><strong>Personnalisation &amp; Écran de veille :</strong> clic droit sur le Bureau → <em>Personnaliser</em> → appliquez un thème (ex. <strong>Thème Nature</strong>) et configurez un <strong>écran de veille</strong> (<strong>Texte 3D</strong> portant votre prénom/nom, avec un délai réglé sur <strong>1 minute</strong>).</li>
  </ol>

  <p><strong>Partie B — Dessiner avec Paint (2 modèles au choix ou combinés) :</strong></p>
  <p>Démarrez <strong>Paint</strong> (dossier <em>Accessoires Windows</em> ou recherche <em>Paint</em>). Réalisez les deux compositions ci-dessous (cliquez sur chaque image pour l'agrandir) :</p>
  <div class="grille-2-col">
    <div class="carte-visuelle">
      <img src="img/TP5b.jpg" class="zoomable" alt="Modèle 1 Paint - Personnage géométrique">
      <div class="legende-img">Modèle 1 (<code>TP5b.jpg</code>) — Formes (ligne, courbe, ovale, rectangle arrondi), remplissage, crayon et texte (<em>Prénom</em>)</div>
    </div>
    <div class="carte-visuelle">
      <img src="img/TP5a.jpg" class="zoomable" alt="Modèle 2 Paint - Scène maison, soleil et arbre">
      <div class="legende-img">Modèle 2 (<code>TP5a.jpg</code>) — Scène illustrée : maison, cheminée, soleil, nuages, arbre et fleurs</div>
    </div>
  </div>
  <p><strong>Enregistrement et fermeture :</strong> enregistrez votre travail dans le dossier <strong>Mes images</strong> (sous <em>Images</em> / <em>Mes documents</em>) sous le nom <code>bateau</code>, puis <strong>fermez</strong> la fenêtre Paint.</p>

  <button type="button" class="toggle-corrige-btn" data-target="corrige-tp5">Afficher le corrigé</button>
  <div id="corrige-tp5" class="corrige-box">
    <strong>Corrigé — TP5 :</strong>
    <ul class="liste-cours">
      <li><strong>Raccourci lecteur D: :</strong> clic droit sur le Bureau → <em>Nouveau → Raccourci</em> → saisir <code>D:\\</code> → <em>Suivant</em> → nommer <code>Lecteur D</code> → <em>Terminer</em>.</li>
      <li><strong>Raccourci Paint :</strong> clic droit sur le Bureau → <em>Nouveau → Raccourci</em> → saisir <code>mspaint</code> → nommer <code>Paint</code> → <em>Terminer</em>.</li>
      <li><strong>Icônes &amp; Barre des tâches :</strong> clic droit sur le Bureau (<em>Affichage</em> / <em>Trier par</em>) et clic droit sur la barre des tâches (<em>Paramètres de la barre des tâches</em>).</li>
      <li><strong>Thème &amp; Écran de veille :</strong> <em>Personnaliser</em> → choisir un thème (<em>Nature</em>) et ouvrir <em>Écran de veille</em> → sélectionner <em>Texte 3D</em>, saisir votre prénom dans <em>Texte</em> et régler le délai sur <code>1</code> minute.</li>
      <li><strong>Dessin &amp; Enregistrement :</strong> utiliser <em>Formes</em>, <em>Remplissage</em>, <em>Crayon</em> et <em>Texte</em> dans Paint, puis <code>Fichier → Enregistrer sous</code> dans <em>Images / Mes images</em> sous le nom <code>bateau</code> avant de fermer (<code>×</code>).</li>
    </ul>
  </div>
</div>
""",
    },
    {
        "file": "seance6_evaluation.html",
        "title": "Séance 6 (1h) — Évaluation : Système d'exploitation",
        "pdf_href": "../ch1cours/seance6_evaluation.pdf",
        "prev": "seance5_gestion_bureau.html",
        "next": None,
        "toc_left": [
            ("#eval-partie1", "1- Partie I : Connaissances théoriques"),
        ],
        "toc_right": [
            ("#eval-partie2", "2- Partie II : Arborescence et manipulations"),
        ],
        "body": """
<div id="eval-partie1" class="titre-section">1- Partie I : Connaissances théoriques</div>
<div class="fiche-box">
  <ol class="liste-cours">
    <li>Définissez un <strong>système d'exploitation</strong> et citez trois de ses rôles principaux.</li>
    <li>Donnez le rôle de chacun des éléments suivants : <strong>le Bureau</strong>, <strong>la barre des tâches</strong>, <strong>l'Explorateur Windows</strong> et <strong>la Corbeille</strong>.</li>
    <li>Répondez par <strong>Vrai</strong> ou <strong>Faux</strong> :
      <ul class="liste-cours">
        <li>Un raccourci est représenté par une petite flèche en bas à gauche de son icône.</li>
        <li>La touche <code>F2</code> permet de renommer un dossier ou un fichier sélectionné.</li>
        <li>L'opération <code>Ctrl + X</code> suivie de <code>Ctrl + V</code> conserve le fichier dans son dossier d'origine.</li>
        <li>Un dossier peut contenir uniquement des fichiers et jamais d'autres dossiers.</li>
      </ul>
    </li>
  </ol>
</div>

<div id="eval-partie2" class="titre-section">2- Partie II : Arborescence et manipulations</div>
<div class="bloc-accent">
  <div class="grille-2-col">
    <div class="tp-image-box">
      <img src="img/image35.png" class="zoomable" alt="Arborescence d'évaluation">
      <div class="legende-img">Document support — Arborescence MODULE 1</div>
    </div>
    <div>
      <ol class="liste-cours">
        <li>En vous aidant de l'arborescence ci-contre, écrivez le <strong>chemin d'accès complet</strong> du fichier <code>cours.doc</code> (en supposant que <code>MODULE 1</code> est à la racine du lecteur <code>D:</code>).</li>
        <li>Indiquez le type de chacun des fichiers suivants : <code>Facteur.xlsx</code>, <code>photo1.jpg</code> et <code>ghiwan.mp3</code>.</li>
        <li>Donnez les étapes pour <strong>restaurer</strong> un fichier supprimé par erreur.</li>
      </ol>
      <button type="button" class="toggle-corrige-btn" data-target="corrige-eval">Afficher le corrigé</button>
      <div id="corrige-eval" class="corrige-box">
        <strong>Corrigé — Évaluation :</strong>
        <ul class="liste-cours">
          <li><strong>1. Définition &amp; rôles :</strong> Logiciel de base gérant le matériel et les logiciels (démarrage, gestion CPU/RAM, périphériques, fichiers).</li>
          <li><strong>2. Rôles :</strong> Bureau (espace de travail principal) ; Barre des tâches (accès au menu Démarrer et aux fenêtres ouvertes) ; Explorateur Windows (navigation et gestion des fichiers/dossiers) ; Corbeille (stockage temporaire des éléments supprimés).</li>
          <li><strong>3. Vrai / Faux :</strong> Vrai ; Vrai ; Faux (<code>Ctrl + X</code> déplace) ; Faux (il peut contenir des sous-dossiers).</li>
          <li><strong>4. Chemin d'accès :</strong> <code>D:\\MODULE 1\\COURS\\2009\\cours.doc</code>.</li>
          <li><strong>5. Types :</strong> <code>.xlsx</code> (classeur Excel / tableur), <code>.jpg</code> (image), <code>.mp3</code> (fichier audio).</li>
          <li><strong>6. Restauration :</strong> Ouvrir la <em>Corbeille</em> → clic droit sur le fichier → <em>Restaurer</em>.</li>
        </ul>
      </div>
    </div>
  </div>
  <p><a href="../../index.html">← Retour au portail des cours</a></p>
</div>
""",
    },
]


def render_page(page: dict) -> str:
    prev_cell = f'<a href="{page["prev"]}">Précédent</a>' if page["prev"] else "Précédent"
    next_cell = f'<a href="{page["next"]}">Suivant</a>' if page["next"] else "Suivant"

    left_items = "\n".join(
        f'        <li><a href="{anchor}">{label}</a></li>'
        for anchor, label in page["toc_left"]
    )
    right_items = "\n".join(
        f'        <li><a href="{anchor}">{label}</a></li>'
        for anchor, label in page["toc_right"]
    )

    menu_html = render_menu_seances(page["file"])

    return f"""<!DOCTYPE html>
<html lang="fr">

<head>
  <link rel="icon" href="data:image/x-icon;base64,AAABAAEAAQEAAAEAIAAwAAAAFgAAACgAAAABAAAAAgAAAAEAIAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAAA==" type="image/x-icon">
  <title>{page["title"]} - Système d'exploitation</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta charset="utf-8">
  <meta http-equiv="X-UA-Compatible" content="IE=edge">
  <link rel="stylesheet" media="screen" type="text/css" title="css" href="../chapitre1/cours.css" />
{PASTEL_STYLE}
</head>

<body>
  <div class="page-wrapper">
    <div class="marge">
      <conteneur><a href="../../index.html"> Accueil </a></conteneur>
      <table width="100%">
        <tr>
          <td width="10%">{prev_cell}</td>
          <td bgcolor="#ff6f61" align="center" width="80%">
            <nav>
              <ul>
                <li class="deroulant"><a> {page["title"]} &ensp;</a>
{menu_html}
                </li>
              </ul>
            </nav>
          </td>
          <td width="10%">{next_cell}</td>
        </tr>
      </table>
    </div>
    <br>

    <conteneur><a href="{page["pdf_href"]}"><img src="img/telecharger.png" alt="Télécharger PDF"></a></conteneur>

    <h2><strong>{page["title"]}</strong></h2>

    <table class="sommaire-tableau">
      <tr>
        <td>
          <ul>
{left_items}
          </ul>
        </td>
        <td>
          <ul>
{right_items}
          </ul>
        </td>
      </tr>
    </table>
{page["body"].strip()}

    <br><br>
    <footer>
      Mohamedelyaagoubi2013@gmail.com<br>
      MOHAMED EL YAAGOUBI <strong class="mot2">##</strong> Lycée Bnou Alyassamine <strong class="mot2">##</strong> Taza
    </footer>
  </div>
{INTERACTIVE_SCRIPT}
</body>

</html>
"""


def build_index_html() -> str:
    return """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Cours INFO — Tronc Commun | Lycée Ibn Al-Yassamine</title>
  <link rel="stylesheet" href="index.css" />
  <style>
    .auto-eval-btn {
      display: inline-block;
      margin-top: 14px;
      padding: 10px 18px;
      border-radius: 8px;
      background-color: #10b981;
      color: #ffffff;
      font-weight: 700;
      text-decoration: none;
      transition: background-color 0.2s ease;
    }
    .auto-eval-btn:hover {
      background-color: #059669;
    }
    .chapter-btn {
      width: 100%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 14px;
      margin-top: 8px;
      border: 1px solid #d1d5db;
      border-radius: 6px;
      background-color: #f9fafb;
      font-weight: 600;
      cursor: pointer;
      text-align: left;
    }
    .chapter-list {
      display: none;
      padding-left: 16px;
      margin-top: 6px;
    }
    .chapter-block.open .chapter-list {
      display: block;
    }
    .subMenu {
      display: none;
    }
    .module-card.open .subMenu {
      display: block;
    }
    .empty-note {
      font-size: 0.9rem;
      color: #6b7280;
      font-style: italic;
      padding: 6px 0;
    }
  </style>
</head>
<body>
  <header class="hero">
    <div class="hero-content">
      <span class="badge">Tronc Commun Lettres &amp; Sciences</span>
      <h1>Portail des cours d'Informatique</h1>
      <p>Cours, exercices, évaluations et travaux pratiques (TP) organisés par module et chapitre.</p>
      <a href="https://mohamedieea.github.io/Gestion-Notes-2027/eleve.html"
         target="_blank"
         rel="noopener noreferrer"
         class="auto-eval-btn">
        🎓 Espace Élève (Auto-évaluation / Quiz)
      </a>
    </div>
    <figure class="hero-media">
      <img src="lycee.jpg" alt="Lycée Ibn Al-Yassamine à Taza" />
      <figcaption>Lycée Ibn Al-Yassamine — Taza</figcaption>
    </figure>
  </header>

  <main class="dashboard" id="menu-accordeon">
    <div class="column left-column">
      <section class="module-card">
        <button class="module-header" type="button" aria-expanded="false">
          <span>Module 1 : Systèmes Informatiques</span>
          <span class="toggle-icon">+</span>
        </button>
        <ul class="subMenu">
          <li><a href="www/chapitre1/definitions.html">Notions et définitions</a></li>
          <li><a href="www/chapitre1/representation.html">Représentation de l’information dans un système informatique</a></li>
          <li><a href="www/chapitre1/structure.html">Structure de base d'un système informatique</a></li>
          <li><a href="www/chapitre1/carte_mere.html">La carte mère</a></li>
          <li><a href="www/chapitre1/logiciels.html">Les types de logiciels</a></li>
          <li><a href="www/chapitre1/eval_syst.html">Évaluations</a></li>
        </ul>
      </section>

      <section class="module-card">
        <button class="module-header" type="button" aria-expanded="false">
          <span>Module 2 : Logiciels</span>
          <span class="toggle-icon">+</span>
        </button>
        <div class="subMenu">
          <div class="chapter-block">
            <button class="chapter-btn" type="button" aria-expanded="false">
              <span>Chapitre 1 : Système d'exploitation (6h)</span>
              <span class="chapter-icon">+</span>
            </button>
            <ul class="chapter-list">
              <li><a href="www/systeme_exploitation/seance1_notions_roles.html">Séance 1 (1h) — Notions, historique Windows &amp; TP1 (Bureau)</a></li>
              <li><a href="www/systeme_exploitation/seance2_explorateur_windows.html">Séance 2 (1h) — Fenêtres, barre des tâches, Explorateur &amp; TP2</a></li>
              <li><a href="www/systeme_exploitation/seance3_dossiers_fichiers.html">Séance 3 (1h) — Notion de dossier et de fichier &amp; TP3 (Structure)</a></li>
              <li><a href="www/systeme_exploitation/seance4_operations_fichiers.html">Séance 4 (1h) — Opérations sur dossiers et fichiers &amp; TP4</a></li>
              <li><a href="www/systeme_exploitation/seance5_gestion_bureau.html">Séance 5 (1h) — La gestion du Bureau &amp; TP5</a></li>
              <li><a href="www/systeme_exploitation/seance6_evaluation.html">Séance 6 (1h) — Évaluation</a></li>
            </ul>
          </div>

          <div class="chapter-block">
            <button class="chapter-btn" type="button" aria-expanded="false">
              <span>Chapitre 2 : Traitement des textes (MS Word 2016)</span>
              <span class="chapter-icon">+</span>
            </button>
            <ul class="chapter-list">
              <li><a href="www/chapitre3/fenetre.html">La fenêtre de l’application</a></li>
              <li><a href="www/chapitre3/mise_en_forme.html">Mise en forme des textes et des paragraphes</a></li>
              <li><a href="www/chapitre3/tableau.html">Insertion des tableaux</a></li>
              <li><a href="www/chapitre3/les_formes.html">Formes, images, WordArt et SmartArt</a></li>
              <li><a href="www/chapitre3/mise_en_page.html">Lettrine, puces, numéros, symboles et équations</a></li>
              <li><a href="www/chapitre3/mise_en_page2.html">Mise en page, arrière-plan, en-tête et pied de page</a></li>
              <li><a href="www/chapitre3/table_des_matieres.html">Table des matières</a></li>
              <li><a href="www/chapitre3/evaluation.html">Évaluations</a></li>
            </ul>
          </div>

          <div class="chapter-block">
            <button class="chapter-btn" type="button" aria-expanded="false">
              <span>Chapitre 3 : Tableurs (MS Excel 2016)</span>
              <span class="chapter-icon">+</span>
            </button>
            <ul class="chapter-list">
              <li><a href="www/chapitre4/definitions.html">Définitions</a></li>
              <li><a href="www/chapitre4/gestion_feuil.html">Gestion d’une feuille de calcul</a></li>
              <li><a href="www/chapitre4/gestion_lignes.html">Gestion des lignes et des colonnes</a></li>
              <li><a href="www/chapitre4/format_cellule.html">Mise en forme des cellules</a></li>
              <li><a href="www/chapitre4/formules.html">Formules et références</a></li>
              <li><a href="www/chapitre4/fonction.html">Les fonctions</a></li>
              <li><a href="www/chapitre4/graphe.html">Représentations graphiques des données</a></li>
              <li><a href="www/chapitre4/evaluations.html">Évaluations</a></li>
            </ul>
          </div>
        </div>
      </section>
    </div>

    <div class="column right-column">
      <section class="module-card">
        <button class="module-header" type="button" aria-expanded="false">
          <span>Module 3 : Algorithmique et Programmation</span>
          <span class="toggle-icon">+</span>
        </button>
        <ul class="subMenu">
          <li><a href="www/chapitre2/algorithme.html">Qu’est-ce qu’un algorithme ?</a></li>
          <li><a href="www/chapitre2/donnees.html">Notions de données</a></li>
          <li><a href="www/chapitre2/structure.html">Structure d’un algorithme</a></li>
          <li><a href="www/chapitre2/instructionsdebase.html">Les instructions de base</a></li>
          <li><a href="www/chapitre2/instructionscontrole.html">Structures de contrôle de base</a></li>
          <li><a href="www/chapitre2/ide.html">Mots clés et compilateurs Python</a></li>
          <li><a href="www/chapitre2/evaluations.html">Évaluations</a></li>
        </ul>
      </section>

      <section class="module-card">
        <button class="module-header" type="button" aria-expanded="false">
          <span>Module 4 : Réseaux informatiques</span>
          <span class="toggle-icon">+</span>
        </button>
        <div class="subMenu">
          <p class="empty-note">Module en préparation (dossier <code>www/reseau</code> prêt).</p>
        </div>
      </section>
    </div>
  </main>

  <footer class="site-footer">
    <p><strong>ELYAAGOUBI</strong> • Lycée Ibn Al-Yassamine • Taza</p>
    <p>Contact : <a href="mailto:mohamedelyaagoubi2013@gmail.com">mohamedelyaagoubi2013@gmail.com</a></p>
  </footer>

  <script>
    document.querySelectorAll(".module-header").forEach((button) => {
      button.addEventListener("click", () => {
        const card = button.closest(".module-card");
        const isOpen = card.classList.toggle("open");
        button.setAttribute("aria-expanded", String(isOpen));
        const icon = button.querySelector(".toggle-icon");
        if (icon) icon.textContent = isOpen ? "−" : "+";
      });
    });

    document.querySelectorAll(".chapter-btn").forEach((button) => {
      button.addEventListener("click", () => {
        const block = button.closest(".chapter-block");
        const isOpen = block.classList.toggle("open");
        button.setAttribute("aria-expanded", String(isOpen));
        const icon = button.querySelector(".chapter-icon");
        if (icon) icon.textContent = isOpen ? "−" : "+";
      });
    });
  </script>
</body>
</html>
"""


def main() -> None:
    for folder in [
        WWW_DIR / "chapitre1",
        WWW_DIR / "chapitre2",
        WWW_DIR / "chapitre3",
        WWW_DIR / "chapitre4",
        SE_DIR,
        IMG_DIR,
        WWW_DIR / "reseau",
    ]:
        folder.mkdir(parents=True, exist_ok=True)

    for page in PAGES:
        target = SE_DIR / page["file"]
        target.write_text(render_page(page).strip() + "\n", encoding="utf-8")

    if INDEX_FILE.exists():
        shutil.copy2(INDEX_FILE, ROOT / "index.html.bak")
    INDEX_FILE.write_text(build_index_html().strip() + "\n", encoding="utf-8")
    print("Pages 'Système d'exploitation' générées avec la page active en vert dans le menu.")


if __name__ == "__main__":
    main()