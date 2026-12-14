# Scénario de démonstration (soutenance) — ~15 minutes (V2)

Prérequis : instance lancée sur http://localhost:8070 (voir `lancement.md`), données V2 migrées et 3 résumés IA générés via Google Gemini (`gemini-3.5-flash-lite`) puis publiés.

## 1. Contexte et limites des 7 fichiers Excel (2 min)
Ouvrir `data/v2/Etudiants.xlsx` et `Notes.xlsx` : montrer les anomalies injectées et documentées dans `data/reports/manifeste_generation_v2.json` (**39 anomalies volontaires** : doublon `E2026005`, filière erronée `MGSI-II`, note `25/20`, absence `AB`, étudiant fantôme `E2026999`, module `MGS-999`, incompatibilité filière `E2026020`/`SDB-201`).

## 2. Le pipeline de migration et la réconciliation (2 min)
Ouvrir `data/reports/cleaning_report_v2.json` + `data/reports/import_report_v2.json` + `data/reports/registre_reconciliation_v2.json` :
- **586 lignes brutes** → **62 décisions tracées** dans le registre (6 corrections de cellules, 1 absence `AB` conservée, 16 rejets de nettoyage, 39 normalisations de domaine email vers `@etu.ensiasd.uiz.ac.ma`).
- Base `ensiasd_erp` : **2 filières** (`MGSI` 22 étu, `SDBDIA` 18 étu), **40 étudiants**, **10 professeurs**, **12 modules**, **12 séances datées**, **11 contrôles**, **11 examens**, **42 surveillances**.
- Notes : **438 notes importées** (218 contrôles + 220 examens) après **36 refus RG-18** (notes rattachées aux 2 évaluations invalides rejetées au nettoyage : `CT-SDB-205` et `EX-SDB-203`) + **197 notes finales calculées** (40 % / 60 %, 23 paires ignorées faute de note de contrôle) = **635 enregistrements** au total.

## 3. Espace Administration (4 min)
Se connecter avec `admin.ensiasd` (`Admin2026!`) :
1. **Dashboard Administration (OWL)** : KPI des filières `MGSI` (moyenne `12,39 / 20`, taux `76,8 %`) et `SDBDIA` (moyenne `12,78 / 20`, taux `84,7 %`).
2. **Scolarité** : 40 étudiants (emails `.uiz.ac.ma`, contacts créés) et 10 professeurs (fiches `hr.employee` liées).
3. **Emplois du temps** : 12 séances datées sur la semaine de cours (blocage conflits RG-09).
4. **Contrôles & Examens** : 11 contrôles + 11 examens + 42 surveillances + 22 événements dans l'agenda Odoo (`calendar.event`).
5. **Notes & Résumés IA** : 635 notes, 3 supports et 3 résumés publiés.

## 4. Espace Professeur & IA réelle en direct (4 min)
Se connecter avec `a.elmansouri@ensiasd.uiz.ac.ma` (`Prof2026!`, P001) :
1. **Dashboard « Ma journée »** : vue filtrée sur ses séances, surveillances et résumés à vérifier.
2. **Saisie des notes** : 122 notes sur ses 2 modules (`MGS-101`, `MGS-103`), note finale verrouillée en lecture seule (RG-19).
3. **Chaîne IA complète** : dépôt PDF → clic **Générer le résumé** → traitement asynchrone immédiat par Google Gemini (`gemini-3.5-flash-lite`, ~2,5 à 13 s selon le support) → état **À vérifier** → clic **Marquer vérifié** (traçabilité de `El Mansouri Ahmed`) → **Publier**.

## 5. Portail Étudiant `/my` & Isolation (2 min)
Se connecter sur `/my` avec `mohamed.alaoui@etu.ensiasd.uiz.ac.ma` (`Etu2026!`, `MGSI`) :
1. `/my/emploi-du-temps` : séances et évaluations `MGSI`.
2. `/my/notes` : uniquement ses propres notes (contrôle, examen, finale, validation).
3. `/my/supports` & `/my/resume/<id>` : support `MGS-103` et son résumé IA publié en lecture seule.
4. Optionnel : se connecter avec `aya.sabri@etu.ensiasd.uiz.ac.ma` (`SDBDIA`) pour prouver qu'aucun contenu `MGSI` n'est visible (RG-14).

## 6. Tests et sécurité (1 min)
Montrer `docs/architecture/conception.md` et le journal `scripts/run_tests.ps1` : **38 tests**, **0 échec**, **0 erreur** (règles métier RG-01..RG-20, portail, isolation et sécurité serveur), plus `scripts/check_secrets.py` (aucun secret dans le dépôt).
