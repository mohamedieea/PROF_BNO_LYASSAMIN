class AppController {
  constructor() {
    this.store = new DataStore();
    this.appConfigService = new AppConfigService(this.store);
    this.classesService = new ClassesConfigService(this.store);
    this.excelService = new ExcelService(this.store);
    this.exportService = new ExportService(this.store);

    this.selectedCahierStudentNums = new Set();
    this.lastSelectedCahierNum = null;
    this.sessionAddedSeances = [];

    this.selectedTpStudentMatricule = null;
    this.draggedStudentMatricule = null;
    this.swapModeActive = false;
    this.swapFirstStudent = null;

    this.currentSem = "S1";
    this.currentTpSem = "1";
    this.currentTpCol = "cc3";
    this.currentTpGroup = "ALL";
    this.currentNoteCol = "cc1";
    this.currentStatsSem = "S1";

    this.init();
  }

  on(id, event, handler) {
    const el = document.getElementById(id);
    if (el) {
      el.addEventListener(event, handler);
    } else {
      console.warn(`Élément introuvable dans le DOM : #${id}`);
    }
  }

  showToast(message) {
    const toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = message;
    toast.classList.remove("hidden");
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => {
      toast.classList.add("hidden");
    }, 3000);
  }

  init() {
    this.bindNavigation();
    this.bindDashboardEvents();
    this.bindClassesEvents();
    this.bindNotesEvents();
    this.bindCahierEvents();
    this.bindTpEvents();
    this.bindStatsEvents();
    this.bindSettingsEvents();

    this.refreshAllViews();
  }

  refreshAllViews() {
    this.populateAllClassSelects();
    this.renderDashboardKPIs();
    this.renderDashboardNotes();
    this.renderClassesView();
    this.renderSaisieNotes();
    this.renderCahierView();
    this.renderTpView();
    this.renderStats();
    this.renderSettingsView();
  }

  /* ==================== NAVIGATION ==================== */
  bindNavigation() {
    const navButtons = document.querySelectorAll(".nav-btn[data-tab]");
    navButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetTab = btn.dataset.tab;
        navButtons.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");

        document.querySelectorAll(".tab-panel").forEach((sec) => {
          sec.classList.remove("active");
        });
        const activeSec = document.getElementById(`tab-${targetTab}`);
        if (activeSec) {
          activeSec.classList.add("active");
        }

        if (targetTab === "dashboard") {
          this.renderDashboardKPIs();
          this.renderDashboardNotes();
        } else if (targetTab === "classes") {
          this.renderClassesView();
        } else if (targetTab === "notes") {
          this.renderSaisieNotes();
        } else if (targetTab === "cahier") {
          this.renderCahierView();
        } else if (targetTab === "tp") {
          this.renderTpView();
        } else if (targetTab === "stats") {
          this.renderStats();
        } else if (targetTab === "params") {
          this.renderSettingsView();
        }
      });
    });
  }

  populateAllClassSelects() {
    const classes = this.classesService.getClasses();
    const selectIds = [
      "dash-class-select",
      "classes-target-select",
      "notes-class-select",
      "cahier-classe",
      "tp-classe",
      "stats-class-select"
    ];

    selectIds.forEach((id) => {
      const sel = document.getElementById(id);
      if (!sel) return;
      const prevValue = sel.value;
      sel.innerHTML = "";
      classes.forEach((cls) => {
        const opt = document.createElement("option");
        opt.value = cls;
        opt.textContent = cls;
        sel.appendChild(opt);
      });
      if (prevValue && classes.includes(prevValue)) {
        sel.value = prevValue;
      } else if (classes.length > 0) {
        sel.value = classes[0];
      }
    });
  }

  /* ==================== 1. DASHBOARD ==================== */
  bindDashboardEvents() {
    this.on("mobile-menu-toggle", "click", () => {
      document.getElementById("sidebar")?.classList.toggle("open");
    });

    this.on("btn-export-xlsx", "click", () => {
      this.exportService.exportClasseurXlsx();
      this.showToast("Classeur Excel (.xlsx) exporté avec succès.");
    });

    this.on("dash-class-select", "change", () => {
      this.renderDashboardNotes();
    });

    this.on("dash-semester-select", "change", (e) => {
      this.currentSem = e.target.value || "S1";
      this.renderDashboardNotes();
    });

    this.on("dash-btn-afficher", "click", () => {
      const semSel = document.getElementById("dash-semester-select");
      if (semSel) this.currentSem = semSel.value || "S1";
      this.renderDashboardNotes();
    });

    document.querySelectorAll("#tab-dashboard .seg-btn[data-sem]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#tab-dashboard .seg-btn[data-sem]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        this.currentSem = btn.dataset.sem;
        this.renderDashboardNotes();
      });
    });

    this.on("btn-export-xlsx-dash", "click", () => {
      this.exportService.exportClasseurXlsx();
    });
  }

  renderDashboardKPIs() {
    const cfg = this.appConfigService.getConfig();
    const activeClasses = this.classesService.getActiveClassesCount();
    const totalStudents = this.classesService.getTotalStudentsCount();
    const totalSeances = (this.store.state?.cahier_journal || []).length;

    let sumMoy = 0;
    let countMoy = 0;
    this.classesService.getClasses().forEach((cls) => {
      const list = this.store.getClassStudents(cls);
      list.forEach((stu) => {
        const m1 = DataStore.computeMoyenne(stu.notes?.S1, stu.bonus);
        const m2 = DataStore.computeMoyenne(stu.notes?.S2, stu.bonus);
        const vals = [m1, m2].filter((v) => v !== null);
        if (vals.length > 0) {
          const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
          sumMoy += avg;
          countMoy++;
        }
      });
    });

    const generalAvg = countMoy > 0 ? (sumMoy / countMoy).toFixed(2) : "0.00";

    const kpiClasses = document.getElementById("kpi-classes-count");
    const kpiStudents = document.getElementById("kpi-students-count");
    const kpiSeances = document.getElementById("kpi-seances-count");
    const kpiAvg = document.getElementById("kpi-general-avg");

    if (kpiClasses) kpiClasses.textContent = activeClasses;
    if (kpiStudents) kpiStudents.textContent = totalStudents;
    if (kpiSeances) kpiSeances.textContent = totalSeances;
    if (kpiAvg) kpiAvg.textContent = generalAvg;

    const dashSub = document.getElementById("dash-subtitle");
    if (dashSub) {
      dashSub.textContent = `${cfg.etablissement} | ${cfg.matiere} | Prof : ${cfg.professeur} (${cfg.annee_scolaire})`;
    }
  }

  renderDashboardNotes() {
    const cls = document.getElementById("dash-class-select")?.value;
    const tbody = document.getElementById("dash-notes-tbody");
    if (!tbody) return;
    tbody.innerHTML = "";

    if (!cls) {
      tbody.innerHTML = `<tr><td colspan="10" class="empty-row">Importez une classe puis cliquez sur « Afficher ».</td></tr>`;
      return;
    }

    const students = this.store.getClassStudents(cls);
    if (!students || students.length === 0) {
      tbody.innerHTML = `<tr><td colspan="10" class="empty-row">Aucun élève dans ${cls}.</td></tr>`;
      return;
    }

    students.forEach((stu, idx) => {
      const notes = stu.notes?.[this.currentSem] || createEmptySemNotes();
      const moy = DataStore.computeMoyenne(notes, stu.bonus);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td>${stu.matricule}</td>
        <td style="text-align:left; font-weight:600;">${stu.nom}</td>
        <td>${notes.cc1 ?? "-"}</td>
        <td>${notes.cc2 ?? "-"}</td>
        <td>${notes.activite ?? "-"}</td>
        <td>${notes.cahier ?? "-"}</td>
        <td>${notes.cc3 ?? notes.tp ?? "-"}</td>
        <td>${notes.cc4 ?? "-"}</td>
        <td style="font-weight:700; color:${moy !== null && moy >= 10 ? "#166534" : "#991b1b"};">${moy !== null ? moy.toFixed(2) : "-"}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  /* ==================== 2. CLASSES & ÉLÈVES ==================== */
  bindClassesEvents() {
    this.on("btn-add-student-modal", "click", () => {
      document.getElementById("modal-add-student")?.classList.remove("hidden");
    });

    this.on("btn-close-modal", "click", () => {
      document.getElementById("modal-add-student")?.classList.add("hidden");
    });

    this.on("form-add-student", "submit", (e) => {
      e.preventDefault();
      const targetClass = document.getElementById("classes-target-select").value;
      try {
        this.store.addStudent(targetClass, {
          matricule: document.getElementById("stu-matricule").value.trim().toUpperCase(),
          nom: document.getElementById("stu-nom").value.trim(),
          date_naiss: document.getElementById("stu-date").value,
          groupe: document.getElementById("stu-groupe").value
        });
        e.target.reset();
        document.getElementById("modal-add-student")?.classList.add("hidden");
        this.refreshAllViews();
      } catch (err) {
        alert(err.message);
      }
    });

    this.on("classes-target-select", "change", () => {
      this.renderClassesStudentsTable();
    });

    this.on("btn-import-single", "click", () => {
      document.getElementById("input-single-xlsx")?.click();
    });

    this.on("input-single-xlsx", "change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const targetClass = document.getElementById("classes-target-select").value;
      try {
        const count = await this.excelService.importSingleFile(file, targetClass);
        alert(`${count} élève(s) importé(s) avec succès dans ${targetClass}.`);
        this.refreshAllViews();
      } catch (err) {
        alert(err.message);
      } finally {
        e.target.value = "";
      }
    });

    this.on("btn-import-multi", "click", () => {
      document.getElementById("input-multi-xlsx")?.click();
    });

    this.on("input-multi-xlsx", "change", async (e) => {
      const files = Array.from(e.target.files);
      if (files.length === 0) return;
      try {
        const total = await this.excelService.importMultipleFiles(files);
        alert(`${total} élève(s) importé(s) sur ${files.length} fichier(s).`);
        this.refreshAllViews();
      } catch (err) {
        alert(err.message);
      } finally {
        e.target.value = "";
      }
    });

    this.on("btn-clear-class", "click", () => {
      const targetClass = document.getElementById("classes-target-select").value;
      if (confirm(`Voulez-vous vraiment vider tous les élèves de la classe ${targetClass} ?`)) {
        this.store.clearClassStudents(targetClass);
        this.refreshAllViews();
      }
    });
  }

  renderClassesView() {
    this.renderClassesStudentsTable();
  }

  renderClassesStudentsTable() {
    const targetClass = document.getElementById("classes-target-select")?.value;
    const tbody = document.getElementById("classes-tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    if (!targetClass) return;

    const students = this.store.getClassStudents(targetClass);
    students.forEach((stu, idx) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td>${targetClass}</td>
        <td>${stu.matricule}</td>
        <td style="text-align:left; font-weight:600;">${stu.nom}</td>
        <td>${stu.date_naiss || "-"}</td>
        <td><span class="badge-group ${stu.groupe === "G2" ? "g2" : "g1"}">${stu.groupe || "G1"}</span></td>
        <td>${ClassesConfigService.formatPosteLabel(stu)}</td>
        <td>
          <button class="btn-danger-sm" data-del-mat="${stu.matricule}">Supprimer</button>
        </td>
      `;
      tr.querySelector("[data-del-mat]").addEventListener("click", () => {
        if (confirm(`Supprimer l'élève ${stu.nom} ?`)) {
          this.store.deleteStudent(targetClass, stu.matricule);
          this.refreshAllViews();
        }
      });
      tbody.appendChild(tr);
    });
  }

  /* ==================== 3. SAISIE DES NOTES ==================== */
  bindNotesEvents() {
    this.on("notes-class-select", "change", () => {
      this.renderSaisieNotes();
    });

    this.on("notes-semester-select", "change", (e) => {
      this.currentSem = e.target.value || "S1";
      this.renderSaisieNotes();
    });

    document.querySelectorAll("#tab-notes .seg-btn[data-sem]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#tab-notes .seg-btn[data-sem]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        this.currentSem = btn.dataset.sem;
        this.renderSaisieNotes();
      });
    });

    document.querySelectorAll("#tab-notes .seg-btn[data-col]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#tab-notes .seg-btn[data-col]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        this.currentNoteCol = btn.dataset.col;
        this.renderSaisieNotes();
      });
    });

    this.on("btn-save-notes", "click", () => {
      this.saveNotesFromInputs();
      alert("Notes enregistrées avec succès.");
      this.renderDashboardKPIs();
      this.renderDashboardNotes();
      this.renderStats();
    });
  }

  renderSaisieNotes() {
    const cls = document.getElementById("notes-class-select")?.value;
    const tbody = document.getElementById("saisie-notes-tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    if (!cls) return;

    const students = this.store.getClassStudents(cls);
    students.forEach((stu, idx) => {
      const notes = stu.notes?.[this.currentSem] || createEmptySemNotes();
      const moy = DataStore.computeMoyenne(notes, stu.bonus);
      const tr = document.createElement("tr");

      const makeInput = (field, val) => {
        const isFocusedCol = field === this.currentNoteCol;
        const v = val !== null && val !== undefined ? val : "";
        return `<input type="number" step="0.25" min="0" max="20" class="note-input ${isFocusedCol ? "focused-col" : ""}" data-mat="${stu.matricule}" data-field="${field}" value="${v}" />`;
      };

      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td>${stu.matricule}</td>
        <td style="text-align:left; font-weight:600;">${stu.nom}</td>
        <td>${makeInput("cc1", notes.cc1)}</td>
        <td>${makeInput("cc2", notes.cc2)}</td>
        <td>${makeInput("activite", notes.activite)}</td>
        <td>${makeInput("cahier", notes.cahier)}</td>
        <td>${makeInput("cc3", notes.cc3 ?? notes.tp)}</td>
        <td>${makeInput("cc4", notes.cc4)}</td>
        <td class="moy-cell" id="moy-${stu.matricule}">${moy !== null ? moy.toFixed(2) : "-"}</td>
      `;

      tr.querySelectorAll("input.note-input").forEach((inp) => {
        inp.addEventListener("input", () => {
          this.saveNotesFromInputs(false);
          const updatedStu = students.find((s) => s.matricule === stu.matricule);
          const newMoy = DataStore.computeMoyenne(updatedStu.notes[this.currentSem], updatedStu.bonus);
          const moyEl = document.getElementById(`moy-${stu.matricule}`);
          if (moyEl) moyEl.textContent = newMoy !== null ? newMoy.toFixed(2) : "-";
        });

        inp.addEventListener("keydown", (e) => {
          if (e.key === "Enter") {
            e.preventDefault();
            const field = inp.dataset.field;
            const nextRow = tr.nextElementSibling;
            if (nextRow) {
              const nextInp = nextRow.querySelector(`input[data-field="${field}"]`);
              if (nextInp) {
                nextInp.focus();
                nextInp.select();
              }
            }
          }
        });
      });

      tbody.appendChild(tr);
    });
  }

  saveNotesFromInputs(shouldPersist = true) {
    const cls = document.getElementById("notes-class-select")?.value;
    if (!cls) return;
    const students = this.store.getClassStudents(cls);
    const inputs = document.querySelectorAll("#saisie-notes-tbody input.note-input");

    inputs.forEach((inp) => {
      const mat = inp.dataset.mat;
      const field = inp.dataset.field;
      const stu = students.find((s) => s.matricule === mat);
      if (!stu) return;

      const raw = inp.value.trim();
      let numVal = raw === "" ? null : parseFloat(raw);
      if (numVal !== null && Number.isNaN(numVal)) numVal = null;

      if (!stu.notes) stu.notes = { S1: createEmptySemNotes(), S2: createEmptySemNotes() };
      if (!stu.notes[this.currentSem]) stu.notes[this.currentSem] = createEmptySemNotes();
      if (numVal !== null) {
        numVal = Math.max(0, Math.min(20, numVal));
      }
      stu.notes[this.currentSem][field] = numVal;
      if (field === "cc3") {
        stu.notes[this.currentSem].tp = numVal;
      }
    });

    if (shouldPersist) {
      this.store.save();
    }
  }

  /* ==================== 4. CAHIER DE TEXTE & ABSENCES ==================== */
  bindCahierEvents() {
    const dateInput = document.getElementById("py-cahier-date");
    if (dateInput && !dateInput.value) {
      dateInput.value = new Date().toISOString().slice(0, 10);
    }

    this.on("cahier-classe", "change", () => {
      this.selectedCahierStudentNums.clear();
      this.lastSelectedCahierNum = null;
      this.renderCahierView();
    });

    this.on("py-cahier-date", "change", () => {
      this.renderCahierView();
    });

    this.on("btn-abs-plus", "click", () => {
      const cls = document.getElementById("cahier-classe")?.value;
      const date = document.getElementById("py-cahier-date")?.value;
      if (!cls || !date) return;
      const nums = Array.from(this.selectedCahierStudentNums);
      if (nums.length === 0) {
        alert("Sélectionnez au moins un élève.");
        return;
      }
      this.store.recordAbsenceForDate(cls, date, nums);
      this.renderCahierView();
    });

    this.on("btn-abs-minus", "click", () => {
      const cls = document.getElementById("cahier-classe")?.value;
      const date = document.getElementById("py-cahier-date")?.value;
      if (!cls || !date) return;
      const nums = Array.from(this.selectedCahierStudentNums);
      if (nums.length === 0) {
        alert("Sélectionnez au moins un élève.");
        return;
      }
      if (typeof this.store.removeAbsenceForDate === "function") {
        this.store.removeAbsenceForDate(cls, date, nums);
      }
      this.renderCahierView();
    });

    this.on("btn-bonus-ok", "click", () => {
      const cls = document.getElementById("cahier-classe")?.value;
      const delta = parseFloat(document.getElementById("cahier-bonus-select")?.value);
      if (!cls || Number.isNaN(delta)) return;
      if (this.selectedCahierStudentNums.size === 0) {
        alert("Sélectionnez au moins un élève.");
        return;
      }
      this.store.applyBonusToStudents(cls, Array.from(this.selectedCahierStudentNums), delta);
      alert(`Bonus (${delta > 0 ? `+${delta}` : delta}) appliqué à ${this.selectedCahierStudentNums.size} élève(s).`);
      this.renderCahierView();
      this.renderDashboardKPIs();
      this.renderDashboardNotes();
      this.renderSaisieNotes();
    });

    this.on("btn-ajouter-cahier-journal", "click", () => {
      const cls = document.getElementById("cahier-classe")?.value;
      const date = document.getElementById("py-cahier-date")?.value;
      const semestre = document.getElementById("cahier-semestre")?.value || "1";
      const selectEl = document.getElementById("cahier-choose-seance");
      const titre = selectEl?.selectedOptions?.[0]?.textContent?.trim() || "Séance";
      const contenu = document.getElementById("cahier-seance-preview")?.value.trim() || "";

      if (!cls || !date) {
        alert("Veuillez renseigner la classe et la date.");
        return;
      }

      const absentsNums = Array.from(this.selectedCahierStudentNums).sort((a, b) => a - b);
      const seance = this.store.addSeance({
        classe: cls,
        date,
        semestre,
        titre,
        contenu,
        absents_nums: absentsNums
      });

      this.store.recordAbsenceForDate(cls, date, absentsNums);
      this.sessionAddedSeances.unshift(seance);
      this.renderCahierView();
      this.renderDashboardKPIs();
      alert("Séance enregistrée dans le cahier journal.");
    });
  }

  renderCahierView() {
    this.renderCahierStudentsGrid();
    this.renderCahierHistoryList();
  }

  renderCahierStudentsGrid() {
    const cls = document.getElementById("cahier-classe")?.value;
    const date = document.getElementById("py-cahier-date")?.value;
    const grid = document.getElementById("py-cahier-students-grid");
    if (!grid) return;
    grid.innerHTML = "";
    if (!cls) return;

    const students = this.store.getClassStudents(cls);
    const absentNumsToday = [];

    students.forEach((stu, idx) => {
      const num = idx + 1;
      const isSelected = this.selectedCahierStudentNums.has(num);
      const isAbsentOnDate = date && Array.isArray(stu.absences) && stu.absences.includes(date);
      if (isAbsentOnDate) absentNumsToday.push(num);

      const pill = document.createElement("div");
      pill.className = `student-pill ${isSelected ? "selected" : ""} ${isAbsentOnDate ? "absent-today" : ""}`;
      pill.innerHTML = `
        <span class="pill-num">N°${num}</span>
        <span class="pill-name" title="${stu.nom}">${stu.nom}</span>
        ${stu.bonus ? `<span class="pill-bonus">${stu.bonus > 0 ? `+${stu.bonus}` : stu.bonus}</span>` : ""}
      `;

      pill.addEventListener("click", (e) => {
        if (e.shiftKey && this.lastSelectedCahierNum !== null) {
          const start = Math.min(this.lastSelectedCahierNum, num);
          const end = Math.max(this.lastSelectedCahierNum, num);
          for (let n = start; n <= end; n++) {
            this.selectedCahierStudentNums.add(n);
          }
        } else {
          if (this.selectedCahierStudentNums.has(num)) {
            this.selectedCahierStudentNums.delete(num);
          } else {
            this.selectedCahierStudentNums.add(num);
          }
          this.lastSelectedCahierNum = num;
        }
        this.renderCahierStudentsGrid();
      });

      grid.appendChild(pill);
    });

    const absZone = document.getElementById("py-absents-nums-zone");
    if (absZone) {
      absZone.textContent = absentNumsToday.length > 0
        ? absentNumsToday.map((n) => `N°${n}`).join(", ")
        : "Aucun absent";
    }
  }

  renderCahierHistoryList() {
    const cls = document.getElementById("cahier-classe")?.value;
    const tbody = document.getElementById("cahier-journal-tbody");
    const countEl = document.getElementById("cahier-journal-count");
    if (!tbody) return;
    tbody.innerHTML = "";
    if (!cls) return;

    const list = (this.store.state?.cahier_journal || []).filter((s) => s.classe === cls);
    if (countEl) countEl.textContent = `${list.length} séance(s)`;

    list.forEach((sec) => {
      const absText =
        Array.isArray(sec.absents_nums) && sec.absents_nums.length > 0
          ? sec.absents_nums.map((n) => `N°${n}`).join(", ")
          : "Aucun";

      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${sec.date}</td>
        <td>S${sec.semestre || "1"}</td>
        <td>${sec.classe}</td>
        <td>${sec.titre}</td>
        <td>${sec.contenu || ""}</td>
        <td>${absText}</td>
        <td><button class="btn-danger-sm" data-del-seance="${sec.id}">Supprimer</button></td>
      `;
      tr.querySelector("[data-del-seance]").addEventListener("click", () => {
        if (confirm("Supprimer cette séance ?")) {
          this.store.deleteSeance(sec.id);
          this.renderCahierView();
          this.renderDashboardKPIs();
        }
      });
      tbody.appendChild(tr);
    });
  }

  /* ==================== 5. SUIVI TP & POSTES ==================== */
  bindTpEvents() {
    this.on("tp-classe", "change", () => {
      this.selectedTpStudentMatricule = null;
      this.swapFirstStudent = null;
      this.renderTpView();
    });

    this.on("tp-semestre", "change", (e) => {
      this.currentTpSem = e.target.value || "1";
      this.renderTpView();
    });

    document.querySelectorAll('input[name="tp-groupe-radio"]').forEach((radio) => {
      radio.addEventListener("change", (e) => {
        this.currentTpGroup = e.target.value || "ALL";
        this.renderTpView();
      });
    });

    this.on("btn-tp-regrouper", "click", () => {
      const cls = document.getElementById("tp-classe")?.value;
      if (!cls) return;
      const n = this.classesService.regrouperPostes(cls, this.currentTpGroup);
      this.store.save();
      this.renderTpView();
      this.renderClassesStudentsTable();
      alert(`Répartition mise à jour (${n} poste(s)).`);
    });

    this.on("btn-tp-permuter", "click", () => {
      this.swapModeActive = !this.swapModeActive;
      this.swapFirstStudent = null;
      const badge = document.getElementById("tp-unsaved-badge");
      if (badge && this.swapModeActive) badge.classList.remove("hidden");
      this.renderTpView();
    });

    this.on("btn-tp-enregistrer", "click", () => {
      const code = prompt("Entrez le code de validation pour enregistrer les notes TP :");
      if (code === null) return;
      if (code.trim() !== "2412" && code.trim() !== "1234") {
        alert("Code incorrect.");
        return;
      }

      const cls = document.getElementById("tp-classe")?.value;
      const students = this.store.getClassStudents(cls);
      const semKey = String(this.currentTpSem).startsWith("S") ? this.currentTpSem : `S${this.currentTpSem}`;

      this.store.save();
      this.renderDashboardKPIs();
      this.renderDashboardNotes();
      this.renderSaisieNotes();
      this.renderStats();
      alert(`Notes et emplacements TP enregistrés (${cls} — ${semKey}).`);
    });
  }

  renderTpView() {
    const cls = document.getElementById("tp-classe")?.value;
    const container = document.getElementById("py-tp-room-grid");
    if (!container) return;
    container.innerHTML = "";
    if (!cls) return;

    const allStudents = this.store.getClassStudents(cls);
    const postMap = new Map();

    allStudents.forEach((stu, idx) => {
      const pCode = stu.poste || `P${Math.floor(idx / 2) + 1}`;
      const seat = Number(stu.seat) === 2 ? 2 : 1;
      if (!postMap.has(pCode)) {
        postMap.set(pCode, { top: null, bottom: null, globalIndexTop: null, globalIndexBot: null });
      }
      const entry = postMap.get(pCode);
      if (seat === 1 && !entry.top) {
        entry.top = stu;
        entry.globalIndexTop = idx + 1;
      } else if (seat === 2 && !entry.bottom) {
        entry.bottom = stu;
        entry.globalIndexBot = idx + 1;
      } else if (!entry.top) {
        entry.top = stu;
        entry.globalIndexTop = idx + 1;
      } else if (!entry.bottom) {
        entry.bottom = stu;
        entry.globalIndexBot = idx + 1;
      }
    });

    const totalPostes = Math.max(12, postMap.size);
    for (let i = 1; i <= totalPostes; i++) {
      const pCode = `P${i}`;
      const entry = postMap.get(pCode) || { top: null, bottom: null, globalIndexTop: null, globalIndexBot: null };
      const wrapper = document.createElement("div");
      wrapper.innerHTML = this.buildPosteCardHtml(pCode, entry);
      if (wrapper.firstElementChild) {
        container.appendChild(wrapper.firstElementChild);
      }
    }

    container.querySelectorAll(".py-tp-student-cell").forEach((cell) => {
      const mat = cell.dataset.mat;
      cell.addEventListener("click", () => {
        if (!mat) return;
        if (this.swapModeActive) {
          if (!this.swapFirstStudent) {
            this.swapFirstStudent = mat;
            this.renderTpView();
          } else if (this.swapFirstStudent !== mat) {
            this.store.swapStudentsPostes(cls, this.swapFirstStudent, mat);
            this.swapFirstStudent = null;
            this.renderTpView();
            this.renderClassesStudentsTable();
          }
          return;
        }
        this.selectedTpStudentMatricule = mat;
        this.renderTpView();
      });
    });
  }

  buildPosteCardHtml(posteCode, entry) {
    const showTop = this.currentTpGroup === "ALL" || this.currentTpGroup === "G1";
    const showBot = this.currentTpGroup === "ALL" || this.currentTpGroup === "G2";

    const topStu = showTop ? entry.top : null;
    const botStu = showBot ? entry.bottom : null;
    const topNum = showTop ? entry.globalIndexTop : null;
    const botNum = showBot ? entry.globalIndexBot : null;

    return `
      <div class="py-tp-poste-card">
        <div class="py-tp-rows">
          <div class="py-tp-seat-row">
            <div class="py-tp-student-cell seat-top ${this.swapFirstStudent === topStu?.matricule || this.selectedTpStudentMatricule === topStu?.matricule ? "is-swap-selected" : ""}"
              data-poste="${posteCode}" data-seat="1" data-mat="${topStu ? topStu.matricule : ""}">
              <span class="py-tp-stu-name">${topStu ? topStu.nom : ""}</span>
              ${topNum ? `<span class="py-tp-stu-num">${topNum}</span>` : ""}
            </div>
          </div>
          <div class="py-tp-seat-row">
            <div class="py-tp-student-cell seat-bottom ${this.swapFirstStudent === botStu?.matricule || this.selectedTpStudentMatricule === botStu?.matricule ? "is-swap-selected" : ""}"
              data-poste="${posteCode}" data-seat="2" data-mat="${botStu ? botStu.matricule : ""}">
              <span class="py-tp-stu-name">${botStu ? botStu.nom : ""}</span>
              ${botNum ? `<span class="py-tp-stu-num">${botNum}</span>` : ""}
            </div>
          </div>
        </div>
        <div class="py-tp-badge-col">
          <div class="py-tp-p-badge">${posteCode}</div>
        </div>
      </div>
    `;
  }

  /* ==================== 6. STATISTIQUES & IMPRESSION ==================== */
  bindStatsEvents() {
    this.on("stats-class-select", "change", () => {
      this.renderStats();
    });

    this.on("btn-print-bilan", "click", () => {
      window.print();
    });
  }

  renderStats() {
    const cls = document.getElementById("stats-class-select")?.value;
    const tbody = document.getElementById("stats-distribution-tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    if (!cls) return;

    const students = this.store.getClassStudents(cls);
    const moyennes = students
      .map((s) => DataStore.computeMoyenne(s.notes?.[this.currentStatsSem], s.bonus))
      .filter((m) => m !== null);

    const effEl = document.getElementById("stat-effectif");
    const moyEl = document.getElementById("stat-moyenne");
    const minMaxEl = document.getElementById("stat-minmax");
    const tauxEl = document.getElementById("stat-taux");

    if (effEl) effEl.textContent = moyennes.length;
    if (moyennes.length === 0) {
      if (moyEl) moyEl.textContent = "0.00";
      if (minMaxEl) minMaxEl.textContent = "- / -";
      if (tauxEl) tauxEl.textContent = "0%";
    } else {
      const avg = moyennes.reduce((a, b) => a + b, 0) / moyennes.length;
      const minVal = Math.min(...moyennes);
      const maxVal = Math.max(...moyennes);
      const admis = moyennes.filter((m) => m >= 10).length;
      const taux = Math.round((admis / moyennes.length) * 100);

      if (moyEl) moyEl.textContent = avg.toFixed(2);
      if (minMaxEl) minMaxEl.textContent = `${minVal.toFixed(2)} / ${maxVal.toFixed(2)}`;
      if (tauxEl) tauxEl.textContent = `${taux}%`;
    }

    const tiers = [
      { label: "< 10 (Insuffisant)", count: moyennes.filter((m) => m < 10).length, color: "#ef4444" },
      { label: "10 – 12 (Passable)", count: moyennes.filter((m) => m >= 10 && m < 12).length, color: "#f59e0b" },
      { label: "12 – 14 (Assez Bien)", count: moyennes.filter((m) => m >= 12 && m < 14).length, color: "#3b82f6" },
      { label: "≥ 14 (Bien / Très Bien)", count: moyennes.filter((m) => m >= 14).length, color: "#10b981" }
    ];

    const total = Math.max(1, moyennes.length);

    tiers.forEach((t) => {
      const pct = Math.round((t.count / total) * 100);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${t.label}</td>
        <td>${t.count}</td>
        <td>${pct}%</td>
        <td>
          <div class="stat-bar-track">
            <div class="stat-bar-fill" style="width:${pct}%; background:${t.color};"></div>
          </div>
        </td>
      `;
      tbody.appendChild(tr);
    });
  }

  /* ==================== 7. PARAMÈTRES & SAUVEGARDE ==================== */
  bindSettingsEvents() {
    this.on("param-nb-classes", "change", (e) => {
      const count = Math.max(1, Math.min(15, parseInt(e.target.value, 10) || 1));
      this.renderClassesInputsGrid(count);
    });

    this.on("form-params", "submit", (e) => {
      e.preventDefault();
      const classInputs = Array.from(document.querySelectorAll("#py-classes-inputs-grid .py-class-name-field"));
      const classes = classInputs.map((inp, idx) => inp.value.trim() || `TCSF-${idx + 1}`);

      this.appConfigService.updateConfig({
        etablissement: document.getElementById("param-etablissement").value.trim(),
        matiere: document.getElementById("param-matiere").value.trim(),
        professeur: document.getElementById("param-prof").value.trim(),
        annee_scolaire: document.getElementById("param-annee").value.trim(),
        nb_classes: classes.length,
        classes
      });

      this.refreshAllViews();
      alert("Paramètres enregistrés avec succès.");
    });

    this.on("btn-export-json", "click", () => {
      const blob = new Blob([JSON.stringify(this.store.state, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `sauvegarde_gestion_notes_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
    });

    this.on("btn-import-json", "click", () => {
      document.getElementById("input-import-json")?.click();
    });

    this.on("input-import-json", "change", (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        try {
          const parsed = JSON.parse(ev.target.result);
          this.store.replaceState(parsed);
          this.refreshAllViews();
          alert("Sauvegarde JSON importée avec succès.");
        } catch (err) {
          alert("Fichier JSON invalide.");
        }
      };
      reader.readAsText(file);
      e.target.value = "";
    });

    this.on("btn-reset-demo", "click", () => {
      if (confirm("Réinitialiser toutes les données de l'application ?")) {
        this.store.resetAll();
        this.refreshAllViews();
        alert("Application réinitialisée.");
      }
    });
  }

  renderSettingsView() {
    const cfg = this.appConfigService.getConfig();
    const etab = document.getElementById("param-etablissement");
    const mat = document.getElementById("param-matiere");
    const prof = document.getElementById("param-prof");
    const ann = document.getElementById("param-annee");
    const nbEl = document.getElementById("param-nb-classes");

    if (etab) etab.value = cfg.etablissement || "";
    if (mat) mat.value = cfg.matiere || "";
    if (prof) prof.value = cfg.professeur || "";
    if (ann) ann.value = cfg.annee_scolaire || "";

    const nbClasses = cfg.classes?.length || cfg.nb_classes || 10;
    if (nbEl) nbEl.value = nbClasses;
    this.renderClassesInputsGrid(nbClasses, cfg.classes);
  }

  renderClassesInputsGrid(count, existingClasses = null) {
    const cfgClasses = existingClasses || this.appConfigService.getConfig().classes || [];
    const container = document.getElementById("py-classes-inputs-grid");
    if (!container) return;
    let html = "";
    for (let i = 0; i < count; i++) {
      const val = cfgClasses[i] || `TCSF-${i + 1}`;
      html += `
        <div class="py-class-mini-row">
          <label>Classe ${i + 1} :</label>
          <input type="text" class="py-class-name-field" value="${val}" />
        </div>
      `;
    }
    container.innerHTML = html;
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  window.app = new AppController();
  if (typeof initSupabaseSync === "function" && window.app && window.app.store) {
    await initSupabaseSync(window.app.store);
  }
});

/* ==================== MODULE AUTONOME SCANNER DOCUMENT (OCR) ==================== */
document.addEventListener("DOMContentLoaded", () => {
  const btnOpen = document.getElementById("btn-open-scan-modal");
  const btnClose = document.getElementById("btn-close-scan-modal");
  const modal = document.getElementById("modal-scan-ocr");
  const inputImg = document.getElementById("input-scan-image");
  const statusEl = document.getElementById("scan-status-bar");
  const textArea = document.getElementById("scan-extracted-textarea");
  const btnExport = document.getElementById("btn-scan-export-direct");
  const btnApply = document.getElementById("btn-apply-scan-notes");

  if (!btnOpen || !modal) return;

  function syncClassOptions() {
    const targetSel = document.getElementById("scan-target-class");
    const sourceSel = document.getElementById("notes-class-select") || document.getElementById("dash-class-select") || document.getElementById("tp-classe");
    if (targetSel && sourceSel) {
      targetSel.innerHTML = sourceSel.innerHTML;
      targetSel.value = sourceSel.value;
    }
  }

  function extractPairsFromText(text) {
    const lines = String(text || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const out = [];
    for (const line of lines) {
      const massarMatch = line.match(/([A-Z]{1,2}\d{7,12})/i);
      const numMatch = line.match(/\b(\d{1,2})\b/);
      const noteMatches = [...line.matchAll(/\b([0-1]?\d(?:[.,]\d{1,2})?|20(?:[.,]0+)?)\b/g)];
      if (noteMatches.length === 0) continue;
      const lastNote = parseFloat(noteMatches[noteMatches.length - 1][1].replace(",", "."));
      if (Number.isNaN(lastNote) || lastNote < 0 || lastNote > 20) continue;
      if (massarMatch) out.push(`${massarMatch[1].toUpperCase()}  ${lastNote}`);
      else if (numMatch) out.push(`${numMatch[1]}  ${lastNote}`);
    }
    return out;
  }

  function parseTextarea(rawText) {
    const lines = String(rawText || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const parsed = [];
    for (const line of lines) {
      const parts = line.split(/[\s;|,\t]+/).filter(Boolean);
      if (parts.length < 2) continue;
      const key = parts[0];
      const noteVal = parseFloat(parts[parts.length - 1].replace(",", "."));
      if (!Number.isNaN(noteVal) && noteVal >= 0 && noteVal <= 20) {
        parsed.push({ key, note: noteVal });
      }
    }
    return parsed;
  }

  btnOpen.addEventListener("click", () => {
    syncClassOptions();
    if (statusEl) statusEl.textContent = "";
    modal.classList.remove("hidden");
    modal.style.display = "flex";
  });

  if (btnClose) {
    btnClose.addEventListener("click", () => {
      modal.classList.add("hidden");
      modal.style.display = "none";
    });
  }

  if (inputImg) {
    inputImg.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      if (statusEl) statusEl.textContent = "⏳ Analyse OCR en cours...";
      try {
        if (typeof Tesseract !== "undefined" && Tesseract.recognize) {
          const result = await Tesseract.recognize(file, "fra+eng", {
            logger: (m) => {
              if (m.status === "recognizing text" && typeof m.progress === "number" && statusEl) {
                statusEl.textContent = `⏳ Reconnaissance : ${Math.round(m.progress * 100)}%`;
              }
            }
          });
          const rawText = (result?.data?.text || "").trim();
          const parsedLines = extractPairsFromText(rawText);
          if (textArea) textArea.value = parsedLines.length > 0 ? parsedLines.join("\n") : rawText;
          if (statusEl) statusEl.textContent = `✅ Scan terminé (${parsedLines.length} ligne(s) détectée(s)).`;
        } else if (statusEl) {
          statusEl.textContent = "⚠️ Tesseract non chargé : saisissez manuellement (N° ou CodeMassar  Note).";
        }
      } catch (err) {
        console.error(err);
        if (statusEl) statusEl.textContent = "❌ Erreur OCR.";
      }
    });
  }

  if (btnExport) {
    btnExport.addEventListener("click", () => {
      const cls = document.getElementById("scan-target-class")?.value || "Classe";
      const sem = document.getElementById("scan-target-sem")?.value || "S1";
      const field = document.getElementById("scan-target-field")?.value || "cc1";
      const pairs = parseTextarea(textArea?.value || "");
      if (pairs.length === 0) {
        alert("Aucune ligne valide détectée.");
        return;
      }
      if (typeof XLSX !== "undefined") {
        const rows = [["Classe", cls, "Semestre", sem, "Colonne", field.toUpperCase()], ["Identifiant", "Note / 20"]];
        pairs.forEach((p) => rows.push([p.key, p.note]));
        const wb = XLSX.utils.book_new();
        const ws = XLSX.utils.aoa_to_sheet(rows);
        XLSX.utils.book_append_sheet(wb, ws, `Scan_${cls}`.slice(0, 31));
        XLSX.writeFile(wb, `Scan_Notes_${cls}_${sem}_${field.toUpperCase()}.xlsx`);
      }
    });
  }

  if (btnApply) {
    btnApply.addEventListener("click", () => {
      const cls = document.getElementById("scan-target-class")?.value;
      const sem = document.getElementById("scan-target-sem")?.value || "S1";
      const field = document.getElementById("scan-target-field")?.value || "cc1";
      const pairs = parseTextarea(textArea?.value || "");
      if (!cls || !window.app || !window.app.classesService) return;

      const rec = window.app.classesService.getClassRecord(cls);
      if (!rec || !rec.students || rec.students.length === 0) {
        alert(`La classe ${cls} est vide.`);
        return;
      }

      let updated = 0;
      pairs.forEach(({ key, note }) => {
        const cleanKey = String(key).trim().toUpperCase();
        const st = rec.students.find((s, idx) => {
          const numStr = String(s.num || idx + 1);
          const matStr = String(s.matricule || "").trim().toUpperCase();
          return numStr === cleanKey || (matStr && matStr === cleanKey);
        });
        if (st) {
          if (!st.notes) st.notes = { S1: {}, S2: {} };
          if (!st.notes[sem]) st.notes[sem] = {};
          st.notes[sem][field] = note;
          updated++;
        }
      });

      if (window.app.store) window.app.store.save();
      if (typeof window.app.refreshAllViews === "function") {
        window.app.refreshAllViews();
      }
      modal.classList.add("hidden");
      modal.style.display = "none";
      alert(`${updated} note(s) injectée(s) dans ${cls} (${sem}).`);
    });
  }
});