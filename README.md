# ENSIASD-ERP — Système de gestion scolaire de l'ENSIASD Taroudant

Projet de fin de module ERP : remplacement de sept fichiers Excel dispersés par un ERP
Odoo 20 centralisé, avec portail étudiant, tableaux de bord et service de résumés de cours par intelligence artificielle.

**Équipe** : BELLAOUI BRAHIM · DAHKOUNE ZAKARIA · SANBOULI MOUNIR — Année universitaire 2026-2027

## Démarrage rapide

```powershell
# 1. Instance dédiée (port 8070, base ensiasd_erp) — n'affecte pas les autres bases
.\scripts\start_instance.ps1

# 2. Ouvrir http://localhost:8070

# 3. Comptes de démonstration (environnement académique local)
#    Administration : admin.ensiasd                        / Admin2026!
#    Professeur P001: a.elmansouri@ensiasd.uiz.ac.ma       / Prof2026!
#    Professeur P006: n.lahlou@ensiasd.uiz.ac.ma           / Prof2026!
#    Étudiant MGSI  : mohamed.alaoui@etu.ensiasd.uiz.ac.ma / Etu2026!
#    Étudiant SDBDIA: aya.sabri@etu.ensiasd.uiz.ac.ma      / Etu2026!
```

## Ce que contient le système

- **Gestion scolaire complète** : 2 filières (`MGSI` — Management et Gouvernance des Systèmes d'Information ; `SDBDIA` — Systèmes Distribués, Big Data et Intelligence Artificielle), 12 modules, 40 étudiants, 10 professeurs, séances datées, contrôles, examens, surveillances, notes (contrôle/examen/note finale 40 % + 60 % configurable, gestion explicite de l'absence `AB`).
- **3 profils séparés** :
  - **Administration** : gestion complète + tableau de bord OWL avec graphiques.
  - **Professeur** : tableau de bord « Ma journée », ses modules, saisie des notes (hors finales), dépôt de supports PDF, génération et publication de résumés IA.
  - **Étudiant (Portail `/my`)** : accès portail isolé sans back-office (notes personnelles, emploi du temps, supports publiés et résumés IA de sa filière).
- **Sécurité et règles métier (`RG-01` à `RG-20`)** : 3 groupes Odoo, `ir.access.csv` avec domaines, contraintes serveur unifiées (conflits de créneaux datés, surveillances, périmètres).
- **Intégration IA asynchrone réelle** : dépôt PDF → extraction `pdfminer.six` → segmentation → appel API compatible OpenAI (`gemini-3.5-flash-lite`, streaming SSE UTF-8) → relecture obligatoire par le professeur → publication aux étudiants.
- **Modules standard Odoo utilisés et justifiés** : **Contacts** (identité unique partagée), **Calendrier** (événements partagés aux évaluations), **Employés** (fiches RH + départements par filière), **Portail** (espace étudiant).

## Structure du dépôt

| Dossier | Contenu |
|---|---|
| `addons/ensiasd_school/` | Module personnalisé Odoo 20 (`models/`, `views/`, `controllers/portal.py`, `security/`, `services/`, `static/`, `tests/`) |
| `config/` | Modèles et configurations générées hors Git (`.conf`) |
| `data/` | Jeux Excel `data/v2/` (et `data/raw/` V1 congelé), sorties `cleaned_v2/`, `rejected_v2/`, `reports/` |
| `migration/` | Pipeline V2 (`clean_and_profile_v2.py`, `import_ensiasd_v2.py`) et archive V1 |
| `scripts/` | Génération des données V2, comptes démo, stats, diagrammes, génération IA, tests (`run_tests.ps1`), lancement (`start_instance.ps1`) |
| `docs/` | Diagrammes vectoriels (`diagrams/`), captures V2 (`screenshots/v2/`), évaluation IA (`evaluation_ia/`), guides (`guides/`), rapport final (`rapport/Rapport_Final_ERP_ENSIASD_V2.pdf`) |
| `AGENTS.md` | Contraintes d'isolation et conventions techniques |
| `TRACEABILITY.md` | Matrice exigences ↔ implémentation ↔ tests ↔ preuves |

## Tests et vérifications

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_tests.ps1
python -X utf8 .\scripts\check_secrets.py
```

- **Suite automatisée** : 38 tests (règles métier, sécurité inter-profils, flux IA asynchrone) — 0 échec, 0 erreur.
- **Statistiques vérifiées** : [docs/stats/project_stats.json](docs/stats/project_stats.json).
- **Rapport académique final** : [docs/rapport/Rapport_Final_ERP_ENSIASD_V2.pdf](docs/rapport/Rapport_Final_ERP_ENSIASD_V2.pdf).
