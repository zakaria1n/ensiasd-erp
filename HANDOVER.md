# HANDOVER — Projet ERP ENSIASD (passation V1→V2 vers Antigravity)

Document produit le 2026-12-13 par l'agent ZCode (fin de mission). Il décrit l'état
EXACT du projet à l'instant T. Aucune opération d'écriture n'a été effectuée pour ce
document (hormis la création de ce fichier).

---

## 1. Contexte du projet

- **Objectif académique** : projet de fin de module ERP — construire un système de
  gestion scolaire pour l'**ENSIASD de Taroudant** (École Nationale Supérieure de
  l'Intelligence Artificielle et Sciences des Données, Université Ibn Zohr) sous
  Odoo 20, avec migration de 7 fichiers Excel « bruits », module personnalisé,
  résumés de cours par IA réelle, 3 profils de droits, tests et rapport académique
  en français. Cahier des charges : `Projets.pdf` (racine, NE JAMAIS MODIFIER).
- **Trinôme** : BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR.
  Année universitaire : 2026-2027. Cadre : projet de 15 jours.
- **Environnement technique** :
  - Odoo **20.0.0 FINAL** natif Windows — installation :
    `C:\Program Files\Odoo 20.0.20261005` (Python bundle 3.12.3 inclus, PostgreSQL 16 port 5432 user `odoo`, wkhtmltopdf dans `thirdparty\`).
  - Dossier projet : `D:\Dev\ERP_PROJET`.
  - Bases **du projet** : `ensiasd_erp` (démo/migrée V2), `ensiasd_erp_test` (tests).
  - Bases **interdites** : `TP_zakaria`, `ensiasdt1` (NE JAMAIS les toucher).
  - Service historique **odoo-server-20.0 (port 8069)** : NE JAMAIS l'arrêter ni modifier. Idem PostgreSQL_For_Odoo.
- **Adresses locales** :
  - Instance projet V2 : `http://localhost:8070` (base ensiasd_erp uniquement, dbfilter strict `^ensiasd_erp$`, list_db off, écoute 127.0.0.1).
  - Instance tests : `http://127.0.0.1:8099` (base ensiasd_erp_test, port 8099).
- **Commandes de lancement** :
  - Démarrer 8070 : `powershell -ExecutionPolicy Bypass -File scripts\start_instance.ps1` (régénère la config depuis `.env`, injecte les variables ENSIASD_AI_*, tourne au premier plan).
  - Suite de tests (recrée ensiasd_erp_test de zéro + installe + teste) : `powershell -ExecutionPolicy Bypass -Command '& "D:\Dev\ERP_PROJET\scripts\run_tests.ps1"'`
  - Shell Odoo (base démo) : `"C:\Program Files\Odoo 20.0.20261005\python\python.exe" -X utf8 "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin" shell -c "D:\Dev\ERP_PROJET\config\odoo_ensiasd.conf" -d ensiasd_erp --no-http`

---

## 2. État du projet avant la V2

**Vérifié réellement en V1** (livraison 5db4120, archive `backups/v1/`) :
- Module `ensiasd_school` installé sur ensiasd_erp : filières, modules, étudiants,
  professeurs, emplois du temps hebdo, contrôles/examens/surveillances, notes avec
  calcul 40/60, supports PDF, résumés IA (appel réel NVIDIA NIM, modèle
  mistralai/mistral-large-4-1t-a52b), portail étudiant V1 (backend interne, pas portal),
  31 tests automatisés verts sur base fraîche.
- Migration des 7 fichiers `data/raw/` : 17 rejets motivés, 233 finales vérifiées
  exactes (0 incohérence) — mais dates incohérentes (mars/mai 2026 vs année 2026-2027).
- Rapport V1 12 pages (`docs/rapport/archive/v1/`), 20 captures V1 (`docs/screenshots/v1/`).
- IA réelle : 101-146 s de génération observées (logs V1).

**Annoncées mais faibles/incorrectes (détectées par l'audit V2)** :
- Conflits d'emploi du temps acceptés à la modification ; surveillance pendant son propre cours possible ; dates hors année acceptées (2015).
- Prof pouvait modifier une note finale ; prof ne pouvait PAS créer de notes.
- Étudiant lisait les 66 contacts et 10 employés (droits internes).
- Doublons d'identité (un même étudiant → 2 contacts, prof → 3).
- « Vérifié par = OdooBot » sur les résumés IA.
- Champ année sans dates ; nom officiel de l'école erroné (GI2/SDIA2, « Génie Informatique »).
- Historique Git contenait filestore + mot de passe (amendé mais objets inatteignables présents).
- Registre des 39 anomalies source : partiel (4 anomalies seulement documentées finement).
- Rapport V1 : incohérences statistiques (16 vs 17 rejets), captures de qualité moyenne.
- Comparaison de modèles IA : disponibilité uniquement, pas de preuve d'exécution.

L'audit complet indépendant est dans `AUDIT_V2.md` (28 anomalies A-xx, 12 faiblesses B-xx, hypothèses D-xx, avec preuves).

---

## 3. Travaux réalisés pendant la V2

Tout est sur la branche `v2`. Commits : ecf1807 (V2-P0), 1a883a0 (modèle métier),
8b9ca39 (portail), cde2a64 (dashboards), a3cd3ab (migration V2) + modifications
non commitées (voir §10).

### Sécurité / Git / config (commit ecf1807)
- Historique Git PURGÉ (7c90ca4 amendé : configs générées avec mot de passe retirées de Git ; reflog+gc ; 0 secret atteignable — vérifié par `scripts/check_secrets.py`).
- `config/odoo_ensiasd*.conf.example` durcis (dbfilter strict, list_db=False, 127.0.0.1) ; configs réelles générées hors Git (`.gitignore`).
- Rotation du `admin_passwd` (dans `.env`, hors Git). Scanner anti-secrets : `scripts/check_secrets.py` (au vert à chaque commit).
- Archive V1 : dumps + filestore + config dans `backups/v1/` (hors Git), rapport V1 archivé, screenshots V1 déplacés.

### Modèle métier (commit 1a883a0) — fichiers `addons/ensiasd_school/models/`
- **`ensiasd_activite.py` (NOUVEAU)** : mixin abstrait « créneau daté » partagé séances/évaluations. Moteur unifié des conflits RG-09/10/16/17/20 appliqué sur création ET modification ; créneaux adjacents autorisés ; fenêtre 06h-22h ; dates UTC via zoneinfo (Africa/Casablanca).
- **`ensiasd_seance.py`** : réécrit — séances DATÉES (`date_activite`) remplaçant la grille hebdo (jour+ancre mars 2026).
- **`ensiasd_evaluation.py`** : mixin évaluation avec état `planifie/annule`, session normale/rattrapage, annulation → suppression événement Calendrier + surveillances, sync surveillances idempotente.
- **`ensiasd_surveillance.py`** : miroir des surveillants ; contrôle RG-10 défensif (surveillance pendant son propre cours refusée).
- **`ensiasd_note.py`** : `absent` (AB ne vaut pas 0), RG-18 (rattachement automatique à l'évaluation passée et non annulée), RG-19 (finales protégées, calcul admin-only), RG-15 UNIQUE avec message RG, RG-05 serveur. **MODIFICATION NON COMMITÉE** : validation pré-insertion `_verifier_vals_pre_creation` (RG-18 même sous sudo, RG-19/05 périmètre) — corrige les « notes fantômes » détectées pendant la migration réelle.
- **`ensiasd_support.py`** : RG-12 serveur (dépôt limité à ses modules) + bouton `action_generer_resume_ia`.
- **`ensiasd_resume.py`** : IA asynchrone — états `attente/en_cours/a_verifier/publie/erreur`, file par `ir.cron._trigger()` (pg_notify, wakeup <1 s), anti-doublon (une seule demande en attente par support), `verifie_par` = professeur connecté (fix A-17), relance après erreur. **NON COMMITÉ** : garde `date_soumission` sur l'anti-doublon + commit désactivé en mode test.
- **`ensiasd_person_mixin.py` (NOUVEAU)** : identité unique par personne (UN contact partagé fiche scolaire + compte utilisateur + fiche employé) ; comptes créés par le code (mot de passe via variable d'environnement, jamais saisi).
- **`ensiasd_filiere.py`** : département Employés synchronisé, moyenne pondérée par coefficients, taux de réussite (≥10/20).
- **`ensiasd_module.py`** : période de cours, nb d'évaluations avec notes manquantes, bouton `action_calculer_finales`.
- **`ensiasd_annee.py`** : `date_debut/date_fin` + `_date_dans_periode` (RG-17).
- **`ensiasd_rules.py` (NOUVEAU)** : référentiel unique RG-01..RG-20 + hypothèses + messages normalisés `erreur("RG-xx", ...)`.
- **`ensiasd_dashboard.py` (NOUVEAU)** : KPIs réels admin/prof (aucune valeur figée).

### Vues / UX (commits 8b9ca39 + cde2a64)
- Toutes les vues mises à jour (champs datés, badges d'état, boutons) : `views/ensiasd_*.xml`.
- **`views/ensiasd_portal_templates.xml` (NOUVEAU)** : portail étudiant natif `/my` — accueil KPIs, bulletin de notes, emploi du temps groupé par jour, supports + téléchargement PDF (vérifié pour un compte portal), lecture résumé IA. Correctif A-11 : étudiants = utilisateurs **PORTAL** (plus d'accès back-office ni aux contacts/employés).
- **`controllers/ensiasd_portal.py` (NOUVEAU)** : `/my`, `/my/notes`, `/my/emploi-du-temps`, `/my/supports`, `/my/resume/<id>` (hérite CustomerPortal, route `/my` redéclarée).
- **`static/src/ensiasd_dashboard/` (NOUVEAU)** : 2 dashboards OWL (admin : KPIs + bar Chart.js moyennes/filière + doughnut finales ; prof : mes modules, prochaines séances, surveillances, file IA). Conventions **Owl 3 / Odoo 20** : `props = useProps(standardActionServiceProps)` (import depuis `@web/webclient/actions/action_plugin`), état via `proxy()` de `@odoo/owl`, **préfixe `this.` obligatoire dans les templates OWL** (pièges découverts en débogage).
- **`views/ensiasd_dashboard_views.xml` (NOUVEAU)** : actions client + menus (« Tableau de bord » admin, « Ma journée » prof).
- Calendriers lisibles : couleur par type de séance/session.

### Sécurité (fichiers `security/`)
- `ir.access.csv` : 36 lignes, domaines RG ; **étudiants = portal** (domaines `user.ensiasd_etudiant_id...`), prof `cru` sur notes de SES modules (peut créer, jamais toucher une finale), supports/résumés publiés seule limite étudiant.
- `ensiasd_security.xml` : groupe Étudiant → implicite **base.group_portal** (fix A-11). ATTENTION : bloc `noupdate=1` — sur une base EXISTANTE migrée, la mise à jour de l'implication a été faite manuellement en base (script shell, procédure en §12).

### Données / migration (commit a3cd3ab)
- `scripts/generate_excel_data_v2.py` (NOUVEAU) : générateur V2 versionné → `data/v2/` (7 fichiers, 39 anomalies injectées, manifeste `data/reports/manifeste_generation_v2.json`). Chronologie corrigée (contrôles 16-27/11/2026, examens 30/11-11/12/2026), filières officielles **IL** et **SDBDIA**, modules IL-1xx/SDB-2xx, domaine `ensiasd.uiz.ac.ma`.
- `migration/clean_and_profile_v2.py` (NOUVEAU) : profilage + nettoyage V2 → `data/cleaned_v2/`, `data/rejected_v2/`, `data/reports/cleaning_report_v2.json` + **registre de réconciliation exhaustif** `data/reports/registre_reconciliation_v2.json` (34 décisions : 16 rejets + 18 corrections, chacune fichier/ligne/colonne/valeur initiale/décision/statut). AB conservé comme `absent=1` (hypothèse absence≠0). Correction domaine mail officiel dans `norm_email` — **VÉRIFICATION INCOMPLÈTE, voir §4/§5**.
- `migration/import_ensiasd_v2.py` (NOUVEAU) : import ORM idempotent (clé métier), séances hebdo projetées sur la semaine du 14/12/2026 (mapping M-07), évaluations AVANT notes (RG-18), notes avec `absent`, savepoint par note, calcul finales en fin. **NON COMMITÉ** : `get_annee()` recrée l'année si absente ; savepoint notes.
- **ensiasd_erp MIGRÉ** : schéma `-u ensiasd_school` OK, purge V1 complète, import V2 : 2 filières, 12 modules, 10 profs, 40 étudiants, 11 contrôles, 11 examens, 12 séances datées, 438 notes + 197 finales (36 refus RG-18 tracés = notes des évaluations rejetées au nettoyage : CT-SDB-205 « module fantôme », EX-SDB-203 « prof manquant »). Idempotence prouvée (pass 2 = 0 création). 8070 relancé et vérifié (200).
- Comptes démo recréés sur ensiasd_erp : profs P001/P006 (`a.elmansouri@…` / `n.lahlou@…`, mdp Prof2026!), étudiants E2026001/E2026021 (logins email, mdp Etu2026!) — **attention logins étudiants encore en `.ac.ma`**, voir §4.
- Fix base ensiasd_erp : groupe Étudiant → implicite portal (3 écritures séquentielles, rôles exclusifs) ; les utilisateurs du test DB fraîche sont corrects d'office.

### Intégration standard (commit a3cd3ab)
- `scripts/preuve_integration.py` (NOUVEAU) : **8/8 preuves** exécutées sur ensiasd_erp (Contacts synchronisés + catégories, Employés par prof + département par filière + grade, Calendrier événement évaluation + annulation nettoyée + surveillance).

### Tests (nouvelle suite, commit via 1a883a0 puis corrections)
- `tests/test_regles_gestion.py` (19 tests) : RG-09/10/11/15/16/17/18/19/20, annulation, absence, moyenne pondérée, RG-12 — **assertions réelles** (messages RG + valeurs exactes).
- `tests/test_securite_profils.py` (12 tests) : matrice inter-profils côté serveur (lecture ses-notes-seulement, prof limité à ses modules, portal sans hr.employee/sans fuite partenaires, supports publiés sa filière, pièce jointe portal).
- `tests/test_ia_async.py` (7 tests) : flux asynchrone complet avec provider MOCK (attente→a_verifier, anti-doublon, erreur+relance, vérification humaine A-17, publication, cascade RG-13, bouton support).
- Anciens tests V1 (`test_school_models.py`, `test_security.py`, `test_ai.py`) SUPPRIMÉS (obsolètes).
- Dernière exécution complète : `logs/tests_20261213_184517.log` → **0 failed, 0 error, 38 tests** — MAIS avant les dernières modifications non commitées (voir §4).

### Documentation
- `AUDIT_V2.md` (début V2) : audit indépendant complet avec preuves.
- `docs/stats/project_stats.json` (NOUVEAU, non commité) : **source unique des statistiques** extraites de la base réelle (à regénérer après la dernière migration — les chiffres dedans correspondent à l'état actuel sauf detail fin).
- `docs/rapport/archive/v1/` : rapport V1 archivé.
- **Non fait** : TRACEABILITY V2, diagrammes, rapport V2, guides mis à jour.

---

## 4. Progression exacte du plan V2

| Étape | État |
|---|---|
| V2-0 Protection (tag/backups/archive) | TERMINÉE ET VÉRIFIÉE |
| V2-0 Audit indépendant (AUDIT_V2.md) | TERMINÉE ET VÉRIFIÉE (probes shell) |
| V2-6 Git & secrets (purge, rotation, scanner) | TERMINÉE ET VÉRIFIÉE (check_secrets vert) |
| V2-2 Logique métier (mixin conflits, lifecycle, notes) | TERMINÉE ET VÉRIFIÉE (sonde 26/26 + suite) |
| V2-4 Portail /my + dashboards OWL | TERMINÉE ET VÉRIFIÉE (navigation réelle navigateur) |
| V2-10 Tests (suite 38) | TERMINÉE ET VÉRIFIÉE au 18:45 (0 failed / 0 error) — **relancer après les derniers changements non commités** |
| V2-5 Sécurité serveur (matrice inter-profils, attachments, sudo) | TERMINÉE ET VÉRIFIÉE (tests dédiés) ; restriction partenaires profs via portal vérifiée |
| V2-8 Migration V2 (générateur→clean→registre→import→QC→idempotence) | TERMINÉE ET VÉRIFIÉE sur ensiasd_erp ET ensiasd_erp_test |
| V2-3 Intégration standard (preuves 8/8) | TERMINÉE ET VÉRIFIÉE ; **Gap Analysis documentée : NON COMMENCÉE** |
| V2-1 Stats source unique (project_stats.json) | TERMINÉE MAIS **À REGENERER** (dernier import a changé les chiffres) |
| V2-1 Nom officiel / chronologie / contexte simulé / registre anomalies / RG unique | TERMINÉE (code + registre JSON) ; **rédaction doc : NON COMMENCÉE** |
| **Correction domaine mail .ac.ma → .uiz.ac.ma** | **EN COURS — C'EST L'INTERRUPTION** |
| V2-7 IA réel (doc long, comparaison modèles, évaluation preuves + grille humaine) | NON COMMENCÉ (mock testé ; appel réel fonctionnel en V1, non rejoué en V2) |
| V2-9 Diagrammes (8) | NON COMMENCÉ (`docs/diagrams/` n'existe pas) |
| V2-11 Captures V2 (bibliothèque + avant/après) | NON COMMENCÉ (`docs/screenshots/v2/` vide) |
| V2-12 Dimension ERP (cadrage, besoins, gap analysis, plan 15j, conduite du changement) | NON COMMENCÉ |
| V2-13 Rapport V2 (21-25 p, cible 23) | NON COMMENCÉ |
| V2-14 Cohérence docs + TRACEABILITY V2 | NON COMMENCÉ |
| V2-15 FINAL_AUDIT_V2.md + comparaison V1/V2 | NON COMMENCÉ |

**Interruption exacte** : je travaillais sur la correction du domaine mail officiel
dans `norm_email` (`migration/clean_and_profile_v2.py`). Dernière opération :
réparation d'un code unreachable (le `return` anticipé court-circuitait le
remplacement de domaine), re-exécution du nettoyage, puis vérification
`data/cleaned_v2/etudiants.csv` → **résultat inattendu : `uiz: 0/40`** (les 40
emails étudiants sont toujours en `@etu.ensiasd.ac.ma` alors que `norm_email`
devrait les réécrire en `@etu.ensiasd.uiz.ac.ma`). Diagnostic non terminé —
hypothèse non vérifiée : la section Étudiants du script construit peut-être
l'email sans passer par `norm_email` (à vérifier autour de la ligne ~150 du
script). **Prochaine opération prévue (à NE PAS poursuivre ici, pour Antigravity)** :
diagnostiquer ce point, re-nettoyer, re-importer étudiants/profs sur ensiasd_erp,
mettre à jour les logins démo, régénérer `project_stats.json`, commit.

---

## 5. État technique actuel (vérifié à l'instant)

- **Serveur 8070** : EN FONCTIONNEMENT, répond 200 sur `http://127.0.0.1:8070/web/login` (relancé à 19:0x après le dernier changement modèle `ensiasd_note.py`).
- **Serveur 8099 (tests)** : ARRÊT au moment de la passation (processus de fond terminé). Pour le relancer : `"C:\Program Files\Odoo 20.0.20261005\python\python.exe" "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin" -c "D:\Dev\ERP_PROJET\config\odoo_ensiasd_test.conf"` (log : `logs/server_test.log`).
- **Module** : installé et à jour (`-u ensiasd_school` exécuté sur ensiasd_erp avant migration).
- **Chargement du code** : le processus 8070 a été redémarré APRÈS la dernière modification de `ensiasd_note.py` → code chargé. **MAIS** `ensiasd_resume.py` (garde date_soumission) et `ensiasd_note.py` (pré-insertion) modifiés après le DERNIER passage complet de la suite de tests → suite à relancer.
- **Base vs code** : `ensiasd_erp` correspond au code (schéma -u + import V2). Une exception : la mise à jour du groupe Étudiant (portal) est faite en BASE (noupdate) — une base recréée d'office la prend du XML ; toute base migrée de V1 doit repasser le script (§12).
- **Mise à jour module restante** : NON nécessaire sur ensiasd_erp (déjà -u). Sur ensiasd_erp_test : recréée à chaque `run_tests.ps1`.
- **Erreurs connues** : voir §8 (36 refus RG-18 = comportement VOULU, tracés ; domaine mail à finir).
- **Incomplet** : résumés IA jamais générés en réel sur la base migrée (support de démo absent d'ensiasd_erp — le fixture démo était sur ensiasd_erp_test ; créer un support + générer pour la démo).
- **Processus en cours** : les deux serveurs Odoo (8070, 8099). Aucun job de fond.
- **Risque redémarrage** : aucun connu — 8070 a déjà redémarré avec ce code.

---

## 6. Architecture et organisation des fichiers

```
D:\Dev\ERP_PROJET\
├── Projets.pdf                  # cahier des charges officiel (NE PAS MODIFIER)
├── AGENTS.md                    # instructions durables (isolation, conventions)
├── AUDIT_V2.md                  # audit indépendant V1 (preuves)
├── PROJECT_PLAN.md, DECISIONS.md, PROGRESS.md, TRACEABILITY.md   # doc V1 (à mettre à jour en V2)
├── .env / .env.example          # secrets (hors Git) / modèle
├── config/
│   ├── odoo_ensiasd.conf(.example)        # instance démo 8070 (générée, hors Git)
│   └── odoo_ensiasd_test.conf(.example)   # instance tests 8099
├── addons/ensiasd_school/       # LE module (voir détail ci-dessous)
├── migration/
│   ├── clean_and_profile_v2.py  # nettoyage V2 + registre réconciliation (récemment créé)
│   ├── import_ensiasd_v2.py     # import ORM idempotent (récemment créé, modifié)
│   └── clean_and_profile.py, import_ensiasd.py  # V1 (congelés, garder en référence)
├── scripts/
│   ├── generate_excel_data_v2.py      # générateur source V2 (récemment créé)
│   ├── generate_excel_data.py         # V1 (congelé)
│   ├── run_tests.ps1                  # suite complète sur base fraîche
│   ├── start_instance.ps1             # lance 8070 (récemment modifié)
│   ├── check_secrets.py               # scanner anti-secrets (pré-commit conseillé)
│   ├── preuve_integration.py          # preuves Contacts/Calendrier/Employés (récemment créé)
│   ├── setup_config.py, init_databases.ps1, dev.sh, setup_demo_users.py (V1), generate_supports_cours.py, run_ai_demo.ps1
│   └── demo_v2_fixture.py             # fixture démo (base test) — redondant avec la vraie migration, candidat suppression
├── data/
│   ├── raw/                     # sources V1 (CONGELÉES, ne jamais modifier)
│   ├── v2/                      # sources V2 (7 xlsx, régénérables par le script)
│   ├── cleaned/ (V1) ; cleaned_v2/ ; rejected_v2/
│   ├── reports/                 # manifestes + cleaning/import/registre _v2
│   └── odoo_data/               # filestore des deux instances (hors Git)
├── docs/
│   ├── rapport/                 # Rapport_Final_ERP_ENSIASD.pdf + archive/v1/ (V1 PDF + source py)
│   ├── stats/project_stats.json # source unique des chiffres (récemment créé)
│   ├── screenshots/v1/ (20) ; screenshots/v2/ (VIDE)
│   ├── guides/ (5 guides V1, à actualiser)
│   └── diagrams/                # N'EXISTE PAS encore (V2-9)
├── audits/                      # sondes shell (probe_v1, probe_v2_models 26/26) + logs
├── backups/v1/                  # dumps + filestore + config V1 (hors Git)
├── logs/                        # journaux (hors Git)
└── HANDOVER.md                  # CE FICHIER
```

Module `addons/ensiasd_school/` :
```
__init__.py, __manifest__.py     # __init__ importe controllers/ (fix V2 important)
models/ (17 fichiers)            # ensiasd_activite (mixin conflits), rules (RG), person_mixin,
                                 # annee, filiere, module, etudiant, professeur, seance,
                                 # evaluation (contrôle+examen), surveillance, note, support,
                                 # resume, dashboard, settings, res_users
controllers/ensiasd_portal.py    # portail étudiant /my
security/ensiasd_security.xml, ir.access.csv
data/ensiasd_data.xml            # année, société ENSIASD, params, cron IA, catégories contacts (noupdate=1)
views/ (14 xml dont ensiasd_portal_templates.xml, ensiasd_dashboard_views.xml)
static/src/ensiasd_dashboard/    # js+xml OWL (admin, prof)
services/ai_provider.py          # provider IA (openai-compatible + mock tests)
tests/ (3 fichiers, 38 tests)
```

**Redondants / à simplifier éventuellement** : `scripts/demo_v2_fixture.py` (scaffolding
avant vraie migration — remplacer par la vraie migration test DB) ; `audits/probe_v1*.py`
(conservés comme preuves d'audit) ; `migration/*_v1` garder comme archive.
**Noms à simplifier éventuellement** : `ensiasd_rules.py`/RG_REFERENTIEL est bien ;
rien d'urgent. **Complexité à surveiller** : `models/ensiasd_activite.py` (moteur
conflits, ~200 lignes — c'est la valeur ajoutée V2, garder) ; les dashboards OWL sont
denses mais standard. **Dépendances ajoutées en V2** : aucune nouvelle lib Python
(zoneinfo = stdlib ; Chart.js déjà dans Odoo ; reportlab (déjà présent côté système)
utilisé par le fixture uniquement).

---

## 7. État fonctionnel

| Domaine | État | Vérifications faites | Problèmes connus |
|---|---|---|---|
| Administration (back-office) | ✅ OK | navigation réelle + suite | — |
| Professeurs | ✅ OK | dashboard « Ma journée » navigué (P001) ; CRUD + compte + employé sync | comptes démo seulement P001/P006 |
| Étudiants (portail /my) | ✅ OK | connexion réelle E2026001, 4 pages naviguées, PDF téléchargé | logins encore `.ac.ma` (§4) |
| Filières | ✅ OK | import (IL, SDBDIA), dept Employés, moyennes pondérées | — |
| Modules scolaires | ✅ OK | import 12, période cours, notes manquantes comptées | — |
| Emplois du temps | ✅ OK | séances datées semaine 14/12 importées ; conflits testés create+write | — |
| Contrôles | ✅ OK | 11 importés ; annulation→agenda+surveillances purgés (tests) | CT-SDB-205 absent car « module fantôme » source (voulu) |
| Examens | ✅ OK | 11 importés ; conflits RG-10/20 testés | EX-SDB-203 absent car « prof manquant » source (voulu) |
| Surveillances | ✅ OK | miroir auto + RG-10 défensif (tests) | — |
| Notes | ✅ OK | 438 importées, RG-18 auto, finales 197 exactes (échantillon 5/5), absence≠0 | refus RG-18 = 36 (voulu, tracés) |
| Supports pédagogiques | ✅ OK | RG-12 serveur testé ; PDF portal téléchargé | aucun support sur ensiasd_erp (créer pour démo) |
| Résumés IA | ⚠️ fonctionnel non rejoué en V2 réel | flux async testé avec MOCK (7 tests) ; appel réel fonctionnait en V1 | générer un résumé réel sur ensiasd_erp (clé IA dans .env) ; grille d'évaluation humaine à produire |
| Tableaux de bord | ✅ OK | navigués (admin + prof), données réelles, 2 charts | 8070 doit être relancé après tout changement OWL |
| Contacts | ✅ OK | preuves 8/8 : identité unique + sync | emails étudiants `.ac.ma` (§4) |
| Calendrier | ✅ OK | événements évaluations + annulation (preuves + tests) | — |
| Employés | ✅ OK | fiche/département/grade (preuves) | — |
| Migration Excel | ✅ OK | idempotence prouvée, registre 34 décisions | domaine mail à finir (§4) |
| Permissions | ✅ OK | 12 tests inter-profils serveur | fix groupe portal = manuel sur base migrée (fait sur ensiasd_erp) |

---

## 8. Tests et anomalies

- **Dernière suite complète** : `logs/tests_20261213_184517.log` → **38 tests, 0 failed, 0 error** (18:45, base ensiasd_erp_test recréée).
- **Non couverts par cette exécution** (modifications postérieures) :
  1. `ensiasd_note.py` — validation pré-insertion RG-18/19/05 (créé pour corriger les notes fantômes de la migration réelle),
  2. `ensiasd_resume.py` — anti-doublon via `date_soumission` + commit désactivé en test,
  3. `norm_email` (domaine uiz) dans le nettoyage,
  4. tests `test_regles_gestion.test_rg19_*` : le pré-check RG-19 sous sudo a changé — les tests exécutés avec un user prof restent valides en principe, **à relancer**.
- **Outil rapide avant relance** : `audits/probe_v2_models.py` (sonde shell 26/26) — relancer via odoo-bin shell sur ensiasd_erp_test si besoin d'un diagnostic rapide sans recréer la base.
- **Anomalies corrigées en V2** : liste complète dans `AUDIT_V2.md` A-01..A-28 — statut : A-01, A-02, A-05, A-07(→registre V2), A-11, A-12, A-13, A-14, A-16, A-17, A-18(partiel vues), A-19, A-20, A-21, A-24, A-25, A-27(file+mock ; évaluation réelle restante), A-28 corrigées. Restent : A-22 (rapport, pour V2-13), A-26 (claims non vérifiés → dans les phases restantes), A-03/A-04/A-06 etc. voir AUDIT_V2.md §1.
- **Anomalies ouvertes** : domaine mail étudiant (§4) ; comptes démo étudiants en `.ac.ma` ; résumé IA réel non encore produit sur la base migrée ; `project_stats.json` à régénérer.
- **Risques régression** : (a) toute base migrée depuis V1 doit repasser le script fix groupe portal ; (b) le pré-check RG-18 sous sudo est VOLONTAIREMENT strict (notes sans évaluation passée refusées même par l'admin) — les scripts d'import doivent créer les évaluations AVANT les notes ; (c) OWL 3 : jamais de `static props`, jamais d'oubli du préfixe `this.` dans les templates ; (d) après tout changement OWL/assets → relancer 8070.

---

## 9. État du rapport académique

- Rapport V1 : `docs/rapport/archive/v1/Rapport_Final_ERP_ENSIASD_V1.pdf` (12 p.) + source `generate_rapport_v1.py.txt`.
- Rapport courant : `docs/rapport/Rapport_Final_ERP_ENSIASD.pdf` — **contenu = V1, pas encore de V2**. Script de génération V1 : `scripts/generate_rapport.py` (à adapter en V2).
- Aucune section V2 corrigée à ce jour ; contradictions statistiques V1 (16/17 rejets, 39 anomalies) à remplacer par les chiffres de `docs/stats/project_stats.json` + `registre_reconciliation_v2.json` (34 décisions, dont 16 rejets) — source unique.
- Diagrammes : **aucun réalisé**. Prévus (8, sources dans `docs/diagrams/`) : AS-IS, TO-BE, architecture, cas d'utilisation UML, modèle de classes, séquence IA async, pipeline migration, états du résumé IA. Outils dispo : Java 21 (PlantUML possible), matplotlib/graphviz/cairosvg en Python système.
- Captures : V1 = 20 (`docs/screenshots/v1/`) ; V2 = **0** (`docs/screenshots/v2/` vide). Priorités V2 : portail 4 pages, dashboards 2, calendriers, formulaire note avec absence, bulletin, registre réconciliation, preuves intégration, IA (avant/après génération), views multi-viewport.
- Corrections académiques restantes : tout le §V2-12 (cadrage, catalogue de besoins, gap analysis standard Odoo vs besoins, plan 15 j / Gantt, conduite du changement), TRACEABILITY V2 (exigences prof vs ajouts équipe), contexte « simulation académique » (phrase « En admettant que… » du sujet), limite 25 pages (cible 23).

---

## 10. État Git et modifications non enregistrées

- **Branche** : `v2` (base : main). Dernier commit : **a3cd3ab** (« V2-P1 : migration V2 complète… »).
- Commits V2 : ecf1807 → 1a883a0 → 8b9ca39 → cde2a64 → a3cd3ab. Tag de protection V1 : `v1-livraison` sur 5db4120.
- **Modifiés NON commités** (dernier `git status`, volontairement laissés en l'état) :
  - `addons/ensiasd_school/models/ensiasd_note.py` (validation pré-insertion RG),
  - `addons/ensiasd_school/models/ensiasd_resume.py` (anti-doublon date_soumission + no-commit en test),
  - `migration/clean_and_profile_v2.py` (registre global + norm_email uiz),
  - `migration/import_ensiasd_v2.py` (get_annee auto-créée + savepoint notes),
  - `scripts/start_instance.ps1` (BOM + ErrorActionPreference Continue — fix démarrage),
  - `data/reports/cleaning_report_v2.json`, `import_report_v2.json`, `registre_reconciliation_v2.json` (régénérés).
- **Non suivis** : `docs/stats/` (project_stats.json), `HANDOVER.md` (ce fichier).
- **Supprimés/renommés** : anciens tests V1 (déjà commités comme suppression dans 1a883a0) ; rien d'autre en attente.
- **Sauvegarde V1** : oui — `backups/v1/` (dump ensiasd_erp_v1_20261213 + ensiasd_erp_test_v1_20261213 + filestore + configs + rapport V1), hors Git. Tag `v1-livraison`.
- **Secrets / vigilance Git** : `.env` hors Git (clé API IA + mots de passe) ; `check_secrets.py` doit rester vert avant tout commit ; configs réelles `config/*.conf` hors Git ; **jamais** réintégrer un dump/filestore dans Git ; historique déjà purgé une fois — éviter tout amend futur qui recréerait des objets inatteignables sans refaire le gc.
- **Consignes** : aucun reset/rollback/stash/commit n'a été fait pour produire ce document ; ne rien supprimer.

---

## 11. Liste complète du travail restant

### A. Obligatoire (conformité sujet / bugs bloquants / sécurité)
1. **Finir le domaine mail** (§4 interruption) : diagnostic `norm_email` section Étudiants, re-clean, re-import fiches (emails/logins démo en `.uiz.ac.ma`), maj registre.
2. **Relancer la suite 38 tests** sur base fraîche après les derniers changements (`run_tests.ps1`) — incl. vérifier que RG-19 pré-insertion ne casse pas `test_rg19_*` ni l'import (chemin sudo).
3. **Régénérer `docs/stats/project_stats.json`** depuis ensiasd_erp après le 1. (source unique des chiffres pour tout le reste).
4. **Registre des anomalies source complet et final** : vérifier que le registre V2 couvre bien les 39 anomalies injectées (manifeste génération ↔ registre réconciliation), l'exporter en annexe du rapport.
5. **Résumé IA réel sur ensiasd_erp** : créer un support PDF, lancer la génération async (clé dans `.env`), capturer états + temps, évaluation factuelle + **grille d'évaluation humaine vierge** (exigence sujet).
6. **Test long document réel** (segmentation multi-segments prouvée) + **comparaison limitée de modèles** (au moins 2 modèles, avec preuves d'exécution, pas seulement disponibilité).
7. **TRACEABILITY V2** : tableau exigences professeur vs réalisations (séparer les ajouts d'équipe) ; ne jamais marquer « VALIDÉE » une exigence non vérifiée.
8. **Cohérence documentaire** : toutes les statistiques citées doivent venir de `project_stats.json` (une seule source).
9. **Rapport V2** : 21-25 pages (cible 23), français académique, archive V1 conservée, source éditable conservée, contrôle visuel page par page.
10. **FINAL_AUDIT_V2.md** : vérification de chaque correction A-xx avec preuve + tableau comparatif objectif V1/V2.
11. Recréer/garder **comptes de démo** fonctionnels (prof + étudiant portal) après le fix email, et un **support + résumé IA** de démo.

### B. Recommandé (qualité / ergonomie / profondeur ERP)
1. **8 diagrammes** dans `docs/diagrams/` (sources + rendus) : AS-IS, TO-BE, architecture, cas d'utilisation, classes, séquence IA, pipeline migration, états résumé IA.
2. **Bibliothèque de captures V2** (~25) + comparatifs avant/après V1↔V2 (calendrier hebdo→daté, portail, dashboards, notes absence, registre).
3. **Dimension ERP documentaire** : cadrage, catalogue de besoins, gap analysis (besoin ↔ standard Odoo ↔ custom), plan 15 j/Gantt, conduite du changement — contenu pour le rapport (§V2-12).
4. Actualiser les **guides** `docs/guides/*` (installation/lancement/demo_soutenance) avec les ports/comptes V2.
5. Vues calendrier : vérifier visuellement le rendu couleur multi-viewport ; soigner la lecture du résumé IA (CSS lecture).
6. Supprimer `scripts/demo_v2_fixture.py` une fois la migration test DB utilisée à la place (ou le marquer obsolete).
7. Message de commit final + PUSH seulement si l'équipe l'autorise (défaut : ne pas pousser).

### C. Facultatif / potentiellement excessif (abandonnable sans risque)
1. OCR local (Tesseract) — la voie PDF texte suffit au sujet.
2. Comparaison exhaustive de nombreux modèles IA — 2 modèles avec preuves suffisent.
3. Multilingual/i18n du module (l'interface FR suffit).
4. Tests navigateur automatisés additionnels (les parcours manuels navigués + captures suffisent pour le rapport).
5. Optimisations de performance (index, batch) — volumes académiques (40 étudiants) sans besoin.
6. Refactorisation poussée des dashboards OWL ou abstraction du provider IA au-delà de l'existant.
7. Audit de sécurité supplémentaire au-delà de la matrice déjà testée.

---

## 12. Instructions de reprise pour Antigravity

**À lire d'abord** : `AGENTS.md` (contraintes absolues), `AUDIT_V2.md` (état V1 + preuves), `docs/stats/project_stats.json`, `data/reports/registre_reconciliation_v2.json`, `logs/tests_20261213_184517.log`, puis ce fichier §4/§8.

**Configuration** : compléter `.env` (déjà rempli) — `ENSIASD_DB_PASSWORD`, `ENSIASD_DB_ADMIN_PASSWD`, `ENSIASD_AI_API_KEY`, `ENSIASD_AI_API_BASE`, `ENSIASD_AI_MODEL`, `ENSIASD_ODOO_ROOT`, mots de passe démo. JAMAIS de secret dans le code/Git/captures/rapport.

**Lancement démo (8070)** :
```
powershell -ExecutionPolicy Bypass -File scripts\start_instance.ps1
# reste au premier plan ; log : logs\odoo_ensiasd.log
```

**Mise à jour du module** :
```
& "C:\Program Files\Odoo 20.0.20261005\python\python.exe" "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin" -c "D:\Dev\ERP_PROJET\config\odoo_ensiasd.conf" -d ensiasd_erp -u ensiasd_school --stop-after-init
# puis relancer start_instance.ps1 (le process doit redémarrer pour charger le code)
```

**Tests** :
```
powershell -ExecutionPolicy Bypass -Command '& "D:\Dev\ERP_PROJET\scripts\run_tests.ps1"'
# recrée ensiasd_erp_test, active le FR via l'assistant base.language.install,
# installe ensiasd_school --test-enable --test-tags /ensiasd_school
# résultat : logs\tests_*.log (UTF-16 ! lire via python decode) + synthèse console
```

**Migration V2 (déjà exécutée ; pour rejouer)** :
```
python -X utf8 scripts\generate_excel_data_v2.py        # régénère data/v2
python -I migration\clean_and_profile_v2.py             # clean + registre
# puis, dans un shell Odoo ensiasd_erp : exécuter migration\import_ensiasd_v2.py (idempotent)
```

**Sondes utiles (lecture seule)** : `audits/probe_v2_models.py` (26 contrôles RG), `scripts/preuve_integration.py` (8 preuves standard) — à passer dans un shell Odoo (`< fichier`).

**Journaux** : `logs/` (tests_*.log en UTF-16 ; odoo_ensiasd.log ; import/clean).

**Points de vigilance** :
1. **NE JAMAIS** toucher aux bases `TP_zakaria` / `ensiasdt1`, ni au service port 8069, ni à `C:\Program Files\Odoo 20.0.20261005\server\odoo.conf`, ni au code source d'Odoo.
2. Écrire les fichiers Python/PowerShell en UTF-8 **avec BOM** pour les .ps1 (PowerShell 5.1) ; console Windows : `python -X utf8`.
3. Odoo 20 / Owl 3 : `props = useProps(standardActionServiceProps)` ; état = `proxy()` de `@odoo/owl` (PAS useState) ; dans les templates OWL les champs d'instance s'écrivent **avec `this.`** ; après modification d'assets/OWL → redémarrer le serveur + `-u`.
4. `ir.access` Odoo 20 (opérations crud/r/ru/cru, restrictions AND) ; `models.Constraint` ; `res.groups.privilege` ; `group_ids` ; `get_str/get_float`.
5. Rôles exclusifs `base.group_user` / `base.group_portal` : migration en **3 étapes** (sortie interne des users → groupe implicite −interne → +portal) — voir §3.
6. RG-18 s'applique sous sudo (volontaire) : toujours importer évaluations avant notes.
7. `--test-enable` interdit `env.cr.commit()` : le modèle `ensiasd_resume` le désactive via `odoo.tools.config["test_enable"]`.
8. Les vues noupdate (`data/ensiasd_data.xml`, groupe étudiant) ne se réappliquent pas sur base existante : corrections de données → scripts shell idempotents.
9. Avant chaque commit : `python -X utf8 scripts/check_secrets.py` (doit rester vert).
10. Les anciennes bases Odoo (`TP_zakaria`, `ensiasdt1`) et le service historique du port 8069 ne doivent **jamais** être modifiés, arrêtés ou interrogés.

**Première tâche logique** : terminer le point d'interruption (§4) — diagnostic `norm_email` sur la section Étudiants du nettoyage V2, re-clean, re-import fiches sur ensiasd_erp, mise à jour des comptes démo, régénération de `docs/stats/project_stats.json`, commit — PUIS relancer `run_tests.ps1` (38/38 attendu) — puis enchaîner §11-A dans l'ordre.
