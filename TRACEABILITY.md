# TRACEABILITY.md — Matrice exigences → implémentation → tests → preuves (V2)

État vérifié au 2026-12-13. Statuts : ✅ VALIDÉE / ⚠️ PARTIELLE / ⬜ EN ATTENTE HUMAINE.

## 1. Exigences du cahier des charges (`Projets.pdf`)

| ID | Exigence | Implémentation V2 | Preuve / Vérification | Statut |
|---|---|---|---|---|
| REQ-01 | Projet ENSIASD Taroudant, trinôme, rapport ≤ 25 pages | Rapport V2 généré en français | [Rapport_Final_ERP_ENSIASD_V2.pdf](file:///d:/Dev/ERP_PROJET/docs/rapport/Rapport_Final_ERP_ENSIASD_V2.pdf) | ✅ |
| REQ-02 | Remplacer les fichiers Excel par Odoo 20 centralisé | Instance dédiée port 8070, base `ensiasd_erp` | [project_stats.json](file:///d:/Dev/ERP_PROJET/docs/stats/project_stats.json), captures V2 | ✅ |
| REQ-03 | Gestion étudiants, professeurs, contrôles, examens, EDT | 15 modèles métier (`addons/ensiasd_school/models/`) | 38/38 tests + navigation 3 profils | ✅ |
| REQ-04 | Service de résumé de cours par IA pour étudiants | `support.py` + `resume.py` + `ai_provider.py` + portail `/my/resume/<id>` | 3 résumés générés et publiés, capture 19 | ✅ |
| REQ-05 | 7 fichiers Excel bruités réalistes | `scripts/generate_excel_data_v2.py` → `data/v2/` | 7 fichiers `.xlsx` (586 lignes brutes) | ✅ |
| REQ-06 | Minimum 30 étu., 8 profs, 10 modules, 2 filières | 40 étudiants, 10 professeurs, 12 modules, 2 filières (`MGSI`, `SDBDIA`) | [project_stats.json](file:///d:/Dev/ERP_PROJET/docs/stats/project_stats.json) | ✅ |
| REQ-07..13 | 7 fichiers sources (Étudiants, Profs, Modules/Filières, Horaires, Contrôles, Examens, Notes) | Profilés et nettoyés par `migration/clean_and_profile_v2.py` | `data/reports/profile_v2_*.json` et `cleaning_report_v2.json` | ✅ |
| REQ-14 | Imperfections réalistes documentées et traitées | 39 anomalies injectées, registre de réconciliation exhaustif (62 décisions) | `manifeste_generation_v2.json` + `registre_reconciliation_v2.json` | ✅ |
| REQ-15 | Cadrage, acteurs, AS-IS / TO-BE, besoins | Chapitres 3–5 du rapport V2 + diagramme 01 | `docs/diagrams/01_as_is_to_be.svg` + rapport | ✅ |
| REQ-16 | Conception, architecture, modèle de données, rôles/droits | Chapitre 6 du rapport V2 + diagrammes 02–04 | `docs/diagrams/02..04.svg` + rapport | ✅ |
| REQ-17 | ≥ 3 modules standard utilisés et justifiés | Contacts (50 fiches scolaires), Calendrier (22 événements), Employés (10 fiches + 2 départements), Portail (`/my`) | `scripts/preuve_integration.py` (8/8) + rapport | ✅ |
| REQ-18 | Module personnalisé (`ensiasd_school`) | `addons/ensiasd_school` v20.0.1.0.0 | Installé sur `ensiasd_erp` et `ensiasd_erp_test` | ✅ |
| REQ-19 | Migration complète : nettoyage, mapping, import, contrôle qualité | `clean_and_profile_v2.py` + `import_ensiasd_v2.py` (idempotent) | 438 notes importées + 197 finales, 16 rejets nettoyage, 36 refus RG-18 | ✅ |
| REQ-20 | Tests et recette (scénarios et résultats) | 38 tests automatisés + recette navigateur 3 profils | `logs/tests_*.log` (38/38) + captures V2 | ✅ |
| REQ-21 | Déploiement et conduite du changement | Chapitre 12 du rapport + `docs/guides/deploiement_formation.md` | Plan de formation et parades documentés | ✅ |
| REQ-22 | Fonction IA intégrée dans le module personnalisé | Workflow 5 états (`attente`, `en_cours`, `a_verifier`, `publie`, `erreur`) + worker immédiat + cron | `test_ia_async.py` + captures 12–14, 18–19 | ✅ |
| REQ-23 | Intégration IA réelle (bouton, enregistré, consultable) | Bouton « Générer un résumé IA », persistance HTML, vérification professeur, consultation `/my/resume/<id>` | 3 résumés réels `gemini-3.5-flash-lite` (2,55–12,88 s) | ✅ |
| REQ-24 | Choix du modèle justifié et méthode décrite | `gemini-3.5-flash-lite` (API OpenAI-compatible) après constat de latence >240 s sur Mistral/NVIDIA NIM | `docs/evaluation_ia/grille_evaluation.md` + rapport §9 | ✅ |
| REQ-25 | Évaluation qualité sur quelques cours et limites | Grille sur 3 cours (`MGS-103`, `SDB-202`, `SDB-203`) | `docs/evaluation_ia/grille_evaluation.md` (confirm. humaine ouverte) | ✅ |
| REQ-26 | Rapport ≤ 25 p, captures, répartition, lien code | Rapport V2 généré, captures réelles V2, tableau de répartition | Champ URL dépôt GitHub à compléter par le trinôme | ⚠️ (URL GitHub à renseigner) |

## 2. Règles de gestion (`addons/ensiasd_school/models/regles.py`)

| Code | Règle | Mécanisme serveur | Test associé |
|---|---|---|---|
| RG-01 | Matricule étudiant unique | `UNIQUE(matricule)` (`etudiant.py`) | Contrainte SQL |
| RG-02 | Identifiant professeur unique | `UNIQUE(matricule)` (`professeur.py`) | Contrainte SQL |
| RG-03 | Note comprise entre 0 et 20 (absence `AB` ≠ 0) | `CHECK(valeur >= 0 AND valeur <= 20)` + champ `absent` (`note.py`) | `test_calcul_finale_formule_exacte_et_absence_ignoree` |
| RG-04 | Compatibilité filière étudiant / module | `@api.constrains("etudiant_id", "module_id")` (`note.py`) | `test_rg04_etudiant_hors_filiere_refuse` |
| RG-05 | Professeur limité aux notes de ses modules | Domaine `ir.access` + garde serveur `create`/`write` (`note.py`) | `test_professeur_limite_aux_notes_de_ses_modules` |
| RG-06 | Étudiant en lecture seule sur ses notes | ACL `r` + profil Portail (`ir.access.csv`) | `test_etudiant_ne_cree_ni_ne_modifie_une_note` |
| RG-07 | Étudiant ne consulte que ses propres notes | Domaine `etudiant_id.user_id = user.id` | `test_etudiant_lit_ses_notes_seulement` |
| RG-08 | Cohérence référentielle | `ondelete="restrict"` / `"cascade"` + champs `required` | Contraintes ORM |
| RG-09 | Pas de conflit d'emploi du temps (prof, salle, filière) | Moteur unifié `activite.py` (`create` et `write`, créneaux adjacents autorisés) | `test_rg09_*` (3 tests) |
| RG-10 | Pas de double surveillance ni surveillance pendant son cours | `activite.py` + `surveillance.py` | `test_rg10_*` (2 tests) |
| RG-11 | Heure de fin strictement postérieure au début | `activite.py` + `CHECK SQL` (`seance.py`, `evaluation.py`) | `test_rg11_fin_avant_debut` |
| RG-12 | Dépôt de support limité aux modules du professeur | Garde serveur `support.py` | `test_rg12_support_hors_modules_refuse` |
| RG-13 | Résumé rattaché au support (`ondelete="cascade"`) | `support_id` requis (`resume.py`) | `test_rg13_cascade_support_resume` |
| RG-14 | Étudiant ne voit que les supports/résumés publiés de sa filière | Domaines `ir.access` + contrôleur `portal.py` | `test_etudiant_ne_voit_que_les_*` (3 tests) |
| RG-15 | Une seule note par étudiant, module, type et session | `UNIQUE(etudiant_id, module_id, type, session)` (`note.py`) | `test_rg15_double_saisie_refusee` |
| RG-16 | Seul un professeur du module assure séance ou évaluation | Moteur `activite.py` | `test_rg16_professeur_hors_module_refuse` |
| RG-17 | Date d'activité dans l'année universitaire | `_date_dans_periode` (`annee.py` + `activite.py`) | `test_rg17_date_hors_periode_academique` |
| RG-18 | Note rattachée à une évaluation passée et non annulée | `_verifier_vals_pre_creation` (`note.py`, y compris sous `sudo`) | `test_rg18_*` (2 tests) + 36 refus migration |
| RG-19 | Note finale protégée ; calcul réservé à l'administration | Garde `create`/`write`/`calculer_notes_finales` (`note.py`) | `test_rg19_finale_protegee_contre_le_professeur` |
| RG-20 | Pas de partage de salle/filière entre séance et évaluation | Moteur unifié `activite.py` | `test_rg20_salle_partagee_entre_seance_et_evaluation` |

## 3. Actions humaines restantes avant remise

- Compléter le nom de l'enseignant encadrant et l'URL du dépôt GitHub sur la page de garde / section 15 du rapport si souhaité.
- Confirmer la grille d'évaluation pédagogique humaine des 3 résumés IA et le tableau de répartition du travail entre les 3 membres.
