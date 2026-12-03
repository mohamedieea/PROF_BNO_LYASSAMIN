const SUPABASE_URL = "https://uwzryqtjxogtrzvepshf.supabase.co";
const SUPABASE_ANON_KEY = "sb_publishable_CxN6Z3CgYYLRbwxkTgpX1Q_bvE5C6su";
const SUPABASE_TABLE = "gestion_notes_state";
const SUPABASE_DOC_ID = "default_state";

function getSupabaseClient() {
  if (typeof window !== "undefined" && window.supabase && typeof window.supabase.createClient === "function") {
    return window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
  }
  return null;
}

async function initSupabaseSync(store, docId = SUPABASE_DOC_ID) {
  if (!store || typeof store.save !== "function") return;
  const sb = getSupabaseClient();
  if (!sb) {
    console.warn("Supabase JS non chargé : vérifiez la balise <script src='https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2'></script>.");
    return;
  }

  const originalSave = store.save.bind(store);

  // 1. Chargement initial depuis Supabase
  try {
    const { data, error } = await sb
      .from(SUPABASE_TABLE)
      .select("payload")
      .eq("id", docId)
      .maybeSingle();

    if (error) {
      console.error("Erreur lecture Supabase :", error.message);
    } else if (data && data.payload && typeof data.payload === "object") {
      store.state = {
        ...store.state,
        ...data.payload,
        config: { ...(store.state?.config || {}), ...(data.payload.config || {}) },
        students: { ...(store.state?.students || {}), ...(data.payload.students || {}) }
      };
      originalSave();
      if (window.app && typeof window.app.refreshAllViews === "function") {
        window.app.refreshAllViews();
      }
    }
  } catch (err) {
    console.error("Exception lecture Supabase :", err);
  }

  // 2. Sauvegarde automatique vers Supabase à chaque store.save()
  store.save = async function (...args) {
    const localResult = originalSave(...args);
    try {
      const { error: upsertError } = await sb
        .from(SUPABASE_TABLE)
        .upsert(
          {
            id: docId,
            payload: store.state,
            updated_at: new Date().toISOString()
          },
          { onConflict: "id" }
        );
      if (upsertError) {
        console.error("Erreur écriture Supabase :", upsertError.message);
      }
    } catch (err) {
      console.error("Exception écriture Supabase :", err);
    }
    return localResult;
  };
}

class AppConfigService {
  constructor(store) {
    this.store = store;
  }

  getConfig() {
    return this.store.state.config;
  }

  async updateConfig(newConfig) {
    this.store.state.config = {
      ...this.store.state.config,
      ...newConfig
    };
    this.store.state.config.classes.forEach((cls) => {
      if (!this.store.state.students[cls]) {
        this.store.state.students[cls] = [];
      }
    });
    await this.store.save();
  }
}

class ClassesConfigService {
  constructor(store) {
    this.store = store;
  }

  getClasses() {
    return this.store.state.config.classes;
  }

  getActiveClassesCount() {
    return this.getClasses().filter((c) => (this.store.state.students[c] || []).length > 0).length;
  }

  getTotalStudentsCount() {
    return this.getClasses().reduce((total, c) => total + (this.store.state.students[c] || []).length, 0);
  }

  static formatPosteLabel(stu) {
    if (!stu || !stu.poste) return "-";
    const posSide = Number(stu.seat) === 2 ? "Bas" : "Haut";
    return `${stu.poste} (${posSide})`;
  }

  regrouperPostes(className, groupe) {
    const allStudents = this.store.getClassStudents(className);

    if (groupe === "G1") {
      const odds = allStudents.filter((_, idx) => (idx + 1) % 2 === 1);
      odds.forEach((stu, posIdx) => {
        stu.groupe = "G1";
        stu.poste = `P${posIdx + 1}`;
        stu.seat = 1;
      });
      return odds.length;
    }

    if (groupe === "G2") {
      const evens = allStudents.filter((_, idx) => (idx + 1) % 2 === 0);
      evens.forEach((stu, posIdx) => {
        stu.groupe = "G2";
        stu.poste = `P${posIdx + 1}`;
        stu.seat = 2;
      });
      return evens.length;
    }

    allStudents.forEach((stu, idx) => {
      const num = idx + 1;
      stu.numero = num;
      stu.groupe = num % 2 === 1 ? "G1" : "G2";
      stu.poste = `P${Math.floor(idx / 2) + 1}`;
      stu.seat = (idx % 2) + 1;
    });

    return allStudents.length;
  }
}

class ExcelService {
  constructor(store) {
    this.store = store;
  }

  /**
   * Extraction fidèle des exports Massar :
   * - Code Massar : lettre(s) + chiffres (ex: C171123570, B166037938, S159021777)
   * - Nom & Prénom : chaîne alphabétique (arabe ou latin)
   * - Date de naissance : format JJ-MM-AAAA ou JJ/MM/AAAA
   * Ignore le numéro interne Massar (ex: 12874743) en tant que matricule.
   */
  parseWorkbookFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const data = new Uint8Array(e.target.result);
          const workbook = XLSX.read(data, { type: "array" });
          const firstSheetName = workbook.SheetNames[0];
          const worksheet = workbook.Sheets[firstSheetName];
          const rows = XLSX.utils.sheet_to_json(worksheet, { header: 1, defval: "" });

          const extracted = [];
          const massarRegex = /^[A-Z]{1,2}\d{7,12}$/i;
          const dateRegex = /^(\d{2}[\/\-]\d{2}[\/\-]\d{4}|\d{4}[\/\-]\d{2}[\/\-]\d{2})$/;

          for (let i = 0; i < rows.length; i++) {
            const row = rows[i].map((cell) => String(cell).trim());
            const massarIdx = row.findIndex((c) => massarRegex.test(c));
            if (massarIdx === -1) continue;

            const matricule = row[massarIdx].toUpperCase();
            let nom = "";
            let date_naiss = "";

            for (let j = 0; j < row.length; j++) {
              if (j === massarIdx) continue;
              const val = row[j];
              if (!val) continue;

              if (dateRegex.test(val)) {
                date_naiss = val;
              } else if (!/^\d+$/.test(val) && val.length > 2) {
                const lower = val.toLowerCase();
                if (
                  !["nom", "prénom", "prenom", "nom & prénom", "nom et prénom", "massar", "code massar", "sexe", "f", "m", "g", "date naissance"].includes(lower)
                ) {
                  if (!nom || j > massarIdx) {
                    if (!nom) nom = val;
                  }
                }
              }
            }

            if (matricule && nom) {
              extracted.push({ matricule, nom, date_naiss });
            }
          }

          resolve({ fileName: file.name, sheetName: firstSheetName, students: extracted });
        } catch (err) {
          reject(err);
        }
      };
      reader.onerror = () => reject(new Error("Impossible de lire le fichier Excel."));
      reader.readAsArrayBuffer(file);
    });
  }

  async importSingleFile(file, targetClass) {
    const parsed = await this.parseWorkbookFile(file);
    if (parsed.students.length === 0) {
      throw new Error("Aucun élève (Code Massar + Nom) détecté dans ce fichier Excel.");
    }
    const existing = this.store.getClassStudents(targetClass);

    parsed.students.forEach((item) => {
      if (!existing.some((s) => s.matricule === item.matricule)) {
        const num = existing.length + 1;
        existing.push({
          numero: num,
          matricule: item.matricule,
          nom: item.nom,
          date_naiss: item.date_naiss,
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
      }
    });
    await this.store.save();
    return parsed.students.length;
  }

  async importMultipleFiles(files) {
    const configuredClasses = this.store.state.config.classes;
    let totalImported = 0;

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const upperName = file.name.toUpperCase();
      const matchedClass =
        configuredClasses.find((c) => upperName.includes(c.toUpperCase())) ||
        configuredClasses[i % configuredClasses.length];
      if (matchedClass) {
        const count = await this.importSingleFile(file, matchedClass);
        totalImported += count;
      }
    }
    return totalImported;
  }
}

class ExportService {
  constructor(store) {
    this.store = store;
  }

  _sanitizeSheetName(name) {
    return String(name).replace(/[\/?*[\]:]/g, "_").substring(0, 31);
  }

  _styleCell(ws, cellRef, { fillRgb = null, fontRgb = null, bold = false, align = "center", border = true, fontSize = 9 }) {
    if (!ws[cellRef]) return;
    const style = {
      font: {
        name: "Arial",
        sz: fontSize,
        bold,
        color: { rgb: fontRgb || "000000" }
      },
      alignment: {
        horizontal: align,
        vertical: "center",
        wrapText: true
      }
    };
    if (fillRgb) {
      style.fill = { patternType: "solid", fgColor: { rgb: fillRgb } };
    }
    if (border) {
      style.border = {
        top: { style: "thin", color: { rgb: "000000" } },
        bottom: { style: "thin", color: { rgb: "000000" } },
        left: { style: "thin", color: { rgb: "000000" } },
        right: { style: "thin", color: { rgb: "000000" } }
      };
    }
    ws[cellRef].s = style;
  }

  exportClasseurXlsx() {
    const wb = XLSX.utils.book_new();
    const cfg = this.store.state.config;
    const classes = cfg.classes || [];

    // 1. ONGLET ACCUEIL
    const accueilRows = [
      [cfg.etablissement, "", "", ""],
      [`Matière : ${cfg.matiere} | Prof : ${cfg.professeur} | Année : ${cfg.annee_scolaire}`, "", "", ""],
      ["", "", "", ""],
      ["CLASSE", "EFFECTIF", "CAHIER DE TEXTE", "LISTE NOTES & ABSENCES"]
    ];

    const linkTargets = [];
    classes.forEach((cls) => {
      const students = this.store.getClassStudents(cls);
      const cahierSheetName = this._sanitizeSheetName(cls);
      const listeSheetName = this._sanitizeSheetName(`liste ${cls}`);
      const rowIndex = accueilRows.length + 1;
      accueilRows.push([cls, students.length, cls, `liste ${cls}`]);
      linkTargets.push({ rowIndex, cahierSheetName, listeSheetName });
    });

    const wsAccueil = XLSX.utils.aoa_to_sheet(accueilRows);
    wsAccueil["!cols"] = [{ wch: 16 }, { wch: 12 }, { wch: 22 }, { wch: 24 }];
    wsAccueil["!merges"] = [
      { s: { r: 0, c: 0 }, e: { r: 0, c: 3 } },
      { s: { r: 1, c: 0 }, e: { r: 1, c: 3 } }
    ];

    ["A1", "B1", "C1", "D1"].forEach((r) =>
      this._styleCell(wsAccueil, r, { fillRgb: "16325C", fontRgb: "FFFFFF", bold: true, fontSize: 11 })
    );
    ["A4", "B4", "C4", "D4"].forEach((r) =>
      this._styleCell(wsAccueil, r, { fillRgb: "D9E1F2", fontRgb: "000000", bold: true })
    );

    linkTargets.forEach(({ rowIndex, cahierSheetName, listeSheetName }) => {
      const cRef = `C${rowIndex}`;
      const dRef = `D${rowIndex}`;
      if (wsAccueil[cRef]) {
        wsAccueil[cRef].l = { Target: `#'${cahierSheetName}'!A1` };
        this._styleCell(wsAccueil, cRef, { fillRgb: "2563EB", fontRgb: "FFFFFF", bold: true });
      }
      if (wsAccueil[dRef]) {
        wsAccueil[dRef].l = { Target: `#'${listeSheetName}'!A1` };
        this._styleCell(wsAccueil, dRef, { fillRgb: "93C5FD", fontRgb: "0F172A", bold: true });
      }
      this._styleCell(wsAccueil, `A${rowIndex}`, { fillRgb: "F8FAFC", bold: true });
      this._styleCell(wsAccueil, `B${rowIndex}`, { fillRgb: "F8FAFC" });
    });

    XLSX.utils.book_append_sheet(wb, wsAccueil, this._sanitizeSheetName("ACCUEIL"));

    // 2. POUR CHAQUE CLASSE : ONGLET CAHIER (<Classe>) + ONGLET LISTE (liste <Classe>)
    classes.forEach((cls) => {
      const students = this.store.getClassStudents(cls);
      const seenDates = new Set();
      const classSeances = this.store.state.cahier_journal.filter((s) => {
        if (s.classe !== cls || seenDates.has(s.date)) return false;
        seenDates.add(s.date);
        return true;
      });

      const cahierRows = [["Date", "classe", "Sujet", "Observations"]];
      if (classSeances.length === 0) {
        for (let k = 1; k <= 4; k++) {
          cahierRows.push(["", cls, "", ""]);
        }
      } else {
        classSeances.forEach((sec) => {
          const absTxt =
            Array.isArray(sec.absents_nums) && sec.absents_nums.length > 0
              ? `Absents : ${sec.absents_nums.map((n) => `N°${n}`).join(", ")}`
              : "Aucun absent";
          cahierRows.push([
            sec.date || "",
            cls,
            `${sec.titre || ""} — ${sec.contenu || ""}`,
            `S${sec.semestre || "1"} | ${absTxt}`
          ]);
        });
      }

      const wsCahier = XLSX.utils.aoa_to_sheet(cahierRows);
      wsCahier["!cols"] = [{ wch: 14 }, { wch: 12 }, { wch: 65 }, { wch: 28 }];
      ["A1", "B1", "C1", "D1"].forEach((r) =>
        this._styleCell(wsCahier, r, { fillRgb: "D9E1F2", bold: true })
      );
      XLSX.utils.book_append_sheet(wb, wsCahier, this._sanitizeSheetName(cls));

      const absenceDatesSet = new Set();
      students.forEach((stu) => (stu.absences || []).forEach((d) => absenceDatesSet.add(d)));
      const absenceDates = Array.from(absenceDatesSet).sort();

      const row1 = [
        "CEN", "", "Nom et Prénom",
        "1 ere semestre", "", "", "", "", "", "",
        "2eme semestre", "", "", "", "", "", "",
        "P",
        ...absenceDates
      ];
      const row2 = [
        "", "", "",
        "C1", "C2", "Activité", "NOTE DU TP", "", "", "MOY",
        "C1", "C2", "Activité", "NOTE DU TP", "", "", "MOY",
        "",
        ...absenceDates.map(() => "")
      ];
      const row3 = [
        "", "", "",
        "", "", "", "cahier", "C3", "C4", "",
        "", "", "", "cahier", "C3", "C4", "",
        "",
        ...absenceDates.map(() => "")
      ];

      const sheetData = [row1, row2, row3];
      const redAbsentCells = [];

      students.forEach((s, idx) => {
        const n1 = s.notes?.S1 || createEmptySemNotes();
        const n2 = s.notes?.S2 || createEmptySemNotes();
        const m1 = DataStore.computeMoyenne(n1, s.bonus);
        const m2 = DataStore.computeMoyenne(n2, s.bonus);
        const absList = s.absences || [];

        const rowCells = [
          s.matricule,
          idx + 1,
          s.nom,
          n1.cc1 ?? "",
          n1.cc2 ?? "",
          n1.activite ?? "",
          n1.cahier ?? "",
          n1.cc3 ?? n1.tp ?? "",
          n1.cc4 ?? "",
          m1 !== null ? m1 : "",
          n2.cc1 ?? "",
          n2.cc2 ?? "",
          n2.activite ?? "",
          n2.cahier ?? "",
          n2.cc3 ?? n2.tp ?? "",
          n2.cc4 ?? "",
          m2 !== null ? m2 : "",
          ClassesConfigService.formatPosteLabel(s)
        ];

        const currentRowNum = sheetData.length + 1;
        absenceDates.forEach((d, dIdx) => {
          const isAbs = absList.includes(d);
          rowCells.push(isAbs ? "A" : "");
          if (isAbs) {
            const colLetter = XLSX.utils.encode_col(18 + dIdx);
            redAbsentCells.push(`${colLetter}${currentRowNum}`);
          }
        });

        sheetData.push(rowCells);
      });

      const wsList = XLSX.utils.aoa_to_sheet(sheetData);
      wsList["!merges"] = [
        { s: { r: 0, c: 0 }, e: { r: 2, c: 0 } },
        { s: { r: 0, c: 1 }, e: { r: 2, c: 1 } },
        { s: { r: 0, c: 2 }, e: { r: 2, c: 2 } },
        { s: { r: 0, c: 3 }, e: { r: 0, c: 9 } },
        { s: { r: 1, c: 6 }, e: { r: 1, c: 8 } },
        { s: { r: 0, c: 10 }, e: { r: 0, c: 16 } },
        { s: { r: 1, c: 13 }, e: { r: 1, c: 15 } },
        { s: { r: 0, c: 17 }, e: { r: 2, c: 17 } }
      ];

      wsList["!cols"] = [
        { wch: 14 }, { wch: 5 }, { wch: 24 },
        { wch: 6 }, { wch: 6 }, { wch: 8 }, { wch: 7 }, { wch: 6 }, { wch: 6 }, { wch: 7 },
        { wch: 6 }, { wch: 6 }, { wch: 8 }, { wch: 7 }, { wch: 6 }, { wch: 6 }, { wch: 7 },
        { wch: 13 },
        ...absenceDates.map(() => ({ wch: 11 }))
      ];

      for (let r = 0; r <= 2; r++) {
        for (let c = 0; c < row1.length; c++) {
          const ref = XLSX.utils.encode_cell({ r, c });
          this._styleCell(wsList, ref, { fillRgb: "D9D9D9", bold: true });
        }
      }

      for (let r = 3; r < sheetData.length; r++) {
        for (let c = 0; c < row1.length; c++) {
          const ref = XLSX.utils.encode_cell({ r, c });
          const isMoyCol = c === 9 || c === 16;
          this._styleCell(wsList, ref, {
            fillRgb: isMoyCol ? "E5E7EB" : null,
            bold: isMoyCol || c === 2,
            align: c === 2 ? "left" : "center"
          });
        }
      }

      redAbsentCells.forEach((cellRef) => {
        this._styleCell(wsList, cellRef, {
          fillRgb: "DC2626",
          fontRgb: "FFFFFF",
          bold: true,
          align: "center"
        });
      });

      XLSX.utils.book_append_sheet(wb, wsList, this._sanitizeSheetName(`liste ${cls}`));
    });

    const fileName = `CAHIER_DE_TEXTE_NOTES_${cfg.etablissement.replace(/\s+/g, "_")}.xlsx`;
    XLSX.writeFile(wb, fileName);
  }
}