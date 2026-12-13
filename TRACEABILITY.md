# TRACEABILITY.md — Matrice exigences → implémentation → tests → preuves

État final au 2026-12-13. Statuts : ✅ VALIDÉE / ❌ ÉCHOUÉE / ⬜ NON VÉRIFIÉE / 🚫 BLOQUÉE.

## Exigences du PDF (REQ-01 → REQ-26)

| ID | Implémentation | Test | Preuve | Statut |
|----|---------------|------|--------|--------|
| REQ-01 Projet ENSIASD, trinôme, rapport ≤ 25 p | Rapport 12 pages, noms exacts | Contrôle visuel des pages | docs/rapport/Rapport_Final_ERP_ENSIASD.pdf (12 p, aucune vide) | ✅ |
| REQ-02 Remplacer Excel par Odoo centralisé | Base + module installés, données migrées | Navigation réelle 3 profils | captures 02→19, import_report.json | ✅ |
| REQ-03 Étudiants/profs/contrôles/examens/EDT | 12 modèles métier | 31 tests unitaires | logs/tests_run11.log | ✅ |
| REQ-04 Résumés de cours IA pour étudiants | ensiasd.resume_ia + workflow 5 états | Génération réelle + consultation | resultats_generation.json, capture 19 | ✅ |
| REQ-05 7 fichiers Excel bruits | scripts/generate_excel_data.py | 7 fichiers présents et lisibles | data/raw/ | ✅ |
| REQ-06 Min 30 étu/8 profs/10 modules/2 filières | 40/10/12/2 importés | Comptage post-import | import_report.json (resume) | ✅ |
| REQ-07 F1 Étudiants | Feuille 41 lignes | Profilage | data/reports/profile_Etudiants.json | ✅ |
| REQ-08 F2 Professeurs | Feuille 11 lignes | Profilage | data/reports/profile_Professeurs.json | ✅ |
| REQ-09 F3 Modules et filières | Feuille 13 lignes | Profilage | data/reports/profile_Modules_Filieres.json | ✅ |
| REQ-10 F4 Horaires | Feuille 15 lignes | Profilage | data/reports/profile_Horaires_Enseignement.json | ✅ |
| REQ-11 F5 Calendrier contrôles | Feuille 13 lignes | Profilage | data/reports/profile_Calendrier_Controles.json | ✅ |
| REQ-12 F6 Calendrier examens | Feuille 13 lignes | Profilage | data/reports/profile_Calendrier_Examens.json | ✅ |
| REQ-13 F7 Notes | Feuille 480 lignes | Profilage | data/reports/profile_Notes.json | ✅ |
| REQ-14 Imperfections réalistes | 39 anomalies injectées | manifeste + nettoyage | data/reports/manifeste_anomalies.json | ✅ |
| REQ-15 Cadrage | docs/architecture/cadrage.md | Revue | fichier (AS-IS/TO-BE/acteurs/besoins/risques) | ✅ |
| REQ-16 Conception | docs/architecture/conception.md + module | Revue + tests | fichier + logs install | ✅ |
| REQ-17 ≥ 3 modules standard justifiés et réellement utilisés | contacts (50 fiches), calendar (22 événements), hr (10 employés) | Comptages + captures | import_report.json, conceptions §3.2 | ✅ |
| REQ-18 Module personnalisé | addons/ensiasd_school 20.0.1.0.0 | Install sur 2 bases | ir_module_module=installed | ✅ |
| REQ-19 Migration complète | profilage→nettoyage→mapping→import→QC | Exécution réelle | cleaning_report.json + import_report.json | ✅ |
| REQ-20 Tests et recette | 31 tests + matrice + recette visuelle | Exécution réelle | logs/tests_run11.log + captures | ✅ |
| REQ-21 Déploiement + conduite du changement | docs/guides/deploiement_formation.md | Revue | fichier (formation, résistances, rollback) | ✅ |
| REQ-22 Module custom : résumé de cours IA | support + résumé + workflow | Tests + dépôt réel | captures 14/15, tests test_ai.py | ✅ |
| REQ-23 Intégration réelle (bouton, enregistré, consultable) | Bouton Générer + états + persistance | 3 générations réelles | logs/generation_ia2.log, capture 10 | ✅ |
| REQ-24 Modèle libre justifié + méthode | mistral-large via NVIDIA NIM ; extraction/segmentation/prompt | Comparatif réel de 4 modèles | DECISIONS.md D-06, grille §méthode | ✅ |
| REQ-25 Évaluation qualité + limites | Grille 4,6/5 sur 3 supports | Lecture comparative résumé↔source | docs/evaluation_ia/grille_evaluation.md | ✅ (évaluation agent ; confirmation humaine restante) |
| REQ-26 Rapport ≤ 25 p, captures, répartition, lien code | 12 pages, 7 captures, tableau répartition, lien placeholder | Contrôle visuel + comptage | Rapport_Final_ERP_ENSIASD.pdf | ✅ (lien dépôt à renseigner) |

## Règles de gestion (RG-01 → RG-14) — toutes ✅ via logs/tests_run11.log (31/31)

| ID | Règle | Test | Preuve |
|----|-------|------|--------|
| RG-01 | Matricule étudiant unique | test_rg01_* | IntegrityError attendu |
| RG-02 | Matricule prof unique | test_rg02_* | idem |
| RG-03 | Note 0–20 | test_rg03_* | CHECK SQL |
| RG-04 | Étudiant/module compatibles | test_rg04_* | ValidationError |
| RG-05 | Prof limité à ses modules | test_rg05_* + capture 13 | 122 vs 706 notes |
| RG-06 | Étudiant ne modifie pas | test_rg06_* | AccessError |
| RG-07 | Étudiant ne voit que ses notes | test_rg07_* + capture 17 | 18/18 notes |
| RG-08 | Cohérence référentielle | contraintes + tests | restrict/requis |
| RG-09 | Pas de conflit EDT | test_rg09_* (3 cas) | ValidationError |
| RG-10 | Pas de surveillance simultanée | test_rg10_* (2 cas) + rejet migration | ValidationError |
| RG-11 | début < fin | test_rg11_* | ValidationError |
| RG-12 | Support rattaché à un module | test_rg12_* | required |
| RG-13 | Résumé lié au support | test_rg13_* | relation |
| RG-14 | Étudiant : publiés de sa filière | test_rg14_* + captures 18/19 | 1 résumé visible |

## Validations humaines restantes (identifiées)

- Confirmation de la répartition prévisionnelle du travail par le trinôme.
- Renseignement de l'URL du dépôt distant avant remise (dépôt Git local initialisé).
- Nom de l'enseignant sur la page de garde (champ « à compléter » volontaire).
- Confirmation pédagogique des résumés IA par un enseignant.
- Vérification finale du rapport par les trois membres.
