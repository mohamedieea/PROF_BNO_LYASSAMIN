const STORAGE_KEY = "gestion_notes_ibn_alyassamine_v8";

const DEFAULT_CONFIG = {
  etablissement: "Lycée Ibn Al-Yassamine",
  annee_scolaire: "2026/2027",
  matiere: "Informatique",
  professeur: "ELYAAG",
  password_tp: "2412",
  classes: [
    "TCSF-1",
    "TCSF-2",
    "TCSF-3",
    "TCSF-4",
    "TCSF-5",
    "TCSF-6",
    "TCSF-7",
    "TCSF-8",
    "TCSF-9",
    "TCSF-10"
  ],
  nb_postes_tp: 21
};

const DEFAULT_DICTIONNAIRE_SEANCES = [
  {
    id: "M1-C1-S1",
    module: "Module I : Généralité sur les systèmes informatiques",
    titre: "Chapitre 1 : Définitions et vocabulaires de base — Séance 1",
    contenu: "séquence 1 | Information : activité 1 la date sur paquet de chocolat / activité 2 Calculer la surface d'un rectangle — définition, supports information, formes d'informations."
  },
  {
    id: "M1-C1-S2",
    module: "Module I : Généralité sur les systèmes informatiques",
    titre: "Chapitre 1 : Définitions et vocabulaires de base — Séance 2",
    contenu: "séquence 2 | La représentation des informations en informatique, les unités de mesure (Bit, Octet, Ko, Mo, Go, To) et définition du traitement."
  },
  {
    id: "M1-C1-S3",
    module: "Module I : Généralité sur les systèmes informatiques",
    titre: "Chapitre 1 : Définitions et vocabulaires de base — Séance 3",
    contenu: "séquence 3 | Qu'est-ce qu'un système informatique — définition, exemples et exercices d'application."
  },
  {
    id: "M1-C2-S1",
    module: "Module I : Généralité sur les systèmes informatiques",
    titre: "Chapitre 2 : Structure de base d'un ordinateur — Séance 1",
    contenu: "séquence 1 | Schéma fonctionnel d'un ordinateur, unité centrale et périphériques d'entrée/sortie/stockage."
  },
  {
    id: "M1-C2-S2",
    module: "Module I : Généralité sur les systèmes informatiques",
    titre: "Chapitre 2 : Structure de base d'un ordinateur — Séance 2",
    contenu: "séquence 2 | Environnement système d'exploitation, gestion des dossiers et fichiers, organisation des postes TP."
  },
  {
    id: "M2-S1",
    module: "Module II : Logiciels d'application (Traitement de texte)",
    titre: "Traitement de texte (MS Word) — Séance 1",
    contenu: "Mise en forme des caractères et des paragraphes, bordures, trames et mise en page."
  }
];

function createEmptySemNotes() {
  return { cc1: "", cc2: "", activite: "", cahier: "", cc3: "", cc4: "", tp: "" };
}

class DataStore {
  constructor() {
    this.state = this.load();
  }

  load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        return {
          config: { ...DEFAULT_CONFIG, ...(parsed.config || {}) },
          dictionnaire_seances:
            Array.isArray(parsed.dictionnaire_seances) && parsed.dictionnaire_seances.length
              ? parsed.dictionnaire_seances
              : [...DEFAULT_DICTIONNAIRE_SEANCES],
          students: parsed.students || {},
          cahier_journal: parsed.cahier_journal || []
        };
      }
    } catch (e) {
      console.error("Erreur lors du chargement :", e);
    }

    const initial = {
      config: { ...DEFAULT_CONFIG },
      dictionnaire_seances: [...DEFAULT_DICTIONNAIRE_SEANCES],
      students: {},
      cahier_journal: []
    };
    DEFAULT_CONFIG.classes.forEach((cls) => {
      initial.students[cls] = [];
    });
    return initial;
  }

  save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
    } catch (e) {
      console.error("Erreur lors de la sauvegarde :", e);
    }
  }

  reset() {
    localStorage.removeItem(STORAGE_KEY);
    this.state = this.load();
    this.save();
  }

  getClassStudents(className) {
    if (!this.state.students[className]) {
      this.state.students[className] = [];
    }
    this.state.students[className].forEach((s) => {
      if (!s.notes) s.notes = { S1: createEmptySemNotes(), S2: createEmptySemNotes() };
      ["S1", "S2"].forEach((sem) => {
        s.notes[sem] = { ...createEmptySemNotes(), ...(s.notes[sem] || {}) };
      });
    });
    return this.state.students[className];
  }

  setClassStudents(className, list) {
    this.state.students[className] = list;
    this.save();
  }

  addStudent(className, studentObj) {
    const list = this.getClassStudents(className);
    if (list.some((s) => s.matricule === studentObj.matricule)) {
      throw new Error(`Le Code Massar ${studentObj.matricule} existe déjà dans ${className}.`);
    }
    const num = list.length + 1;
    list.push({
      numero: num,
      matricule: studentObj.matricule,
      nom: studentObj.nom,
      date_naiss: studentObj.date_naiss || "",
      groupe: num % 2 === 1 ? "G1" : "G2",
      poste: `P${Math.floor((num - 1) / 2) + 1}`,
      seat: ((num - 1) % 2) + 1,
      bonus: 0,
      notes: {
        S1: createEmptySemNotes(),
        S2: createEmptySemNotes()
      },
      absences: []
    });
    this.save();
  }

  removeStudent(className, matricule) {
    const list = this.getClassStudents(className).filter((s) => s.matricule !== matricule);
    list.forEach((s, idx) => {
      s.numero = idx + 1;
    });
    this.state.students[className] = list;
    this.save();
  }

  findSeanceByClassAndDate(className, date) {
    return this.state.cahier_journal.find((x) => x.classe === className && x.date === date) || null;
  }

  /**
   * 1 seule séance par date et par classe :
   * Si la séance existe déjà à cette date, renvoie { status: "EXISTS" } sauf si forceModify = true.
   */
  addOrUpdateSeanceUniquePerDate(entry, forceModify = false) {
    const existingIdx = this.state.cahier_journal.findIndex(
      (x) => x.classe === entry.classe && x.date === entry.date
    );

    if (existingIdx !== -1 && !forceModify) {
      return { status: "EXISTS", existing: this.state.cahier_journal[existingIdx] };
    }

    if (existingIdx !== -1 && forceModify) {
      this.state.cahier_journal[existingIdx] = {
        ...this.state.cahier_journal[existingIdx],
        ...entry,
        id: this.state.cahier_journal[existingIdx].id
      };
      this.save();
      return { status: "MODIFIED", entry: this.state.cahier_journal[existingIdx] };
    }

    this.state.cahier_journal.unshift(entry);
    this.save();
    return { status: "ADDED", entry };
  }

  static computeMoyenne(noteObj, bonus = 0) {
    if (!noteObj) return null;
    const parseNum = (v) =>
      v !== "" && v !== null && v !== undefined && !isNaN(parseFloat(v)) ? parseFloat(v) : null;

    const actVal = parseNum(noteObj.activite);
    const otherVals = [noteObj.cc1, noteObj.cc2, noteObj.cahier, noteObj.cc3, noteObj.cc4, noteObj.tp]
      .map(parseNum)
      .filter((v) => v !== null);

    if (otherVals.length === 0 && actVal === null) return null;

    let baseAvg;
    if (actVal !== null && otherVals.length > 0) {
      const othersAvg = otherVals.reduce((a, b) => a + b, 0) / otherVals.length;
      baseAvg = othersAvg * 0.75 + actVal * 0.25;
    } else if (actVal !== null && otherVals.length === 0) {
      baseAvg = actVal;
    } else {
      baseAvg = otherVals.reduce((a, b) => a + b, 0) / otherVals.length;
    }

    const finalVal = Math.max(0, Math.min(20, baseAvg + (parseFloat(bonus) || 0)));
    return +finalVal.toFixed(2);
  }
}
