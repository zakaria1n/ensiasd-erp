<p align="center">
  <img src="docs/rapport/assets/logos/ensiasd_erp_logo.png" alt="ENSIASD ERP — Gestion scolaire, Données &amp; IA" width="180" />
</p>

<h1 align="center">ENSIASD-ERP — Système de gestion académique</h1>

<p align="center">
  Système de gestion scolaire intégré sous <strong>Odoo 20 Community</strong> pour l’<strong>ENSIASD Taroudant</strong> (Université Ibn Zohr) : centralisation du référentiel académique, contrôle automatique des conflits horaires, portail étudiant natif et synthèse de cours par intelligence artificielle.
</p>

---

## Contexte académique

- **Établissement** : École Nationale Supérieure de l’Intelligence Artificielle et Sciences des Données (ENSIASD Taroudant — Université Ibn Zohr)
- **Filière** : Management et Gouvernance des Systèmes d’Information (MGSI)
- **Cadre** : Projet de fin de module *Progiciels de gestion intégrés (ERP)* — jeu de données fictif simulé (cahier des charges : [Projets.pdf](Projets.pdf))
- **Année universitaire** : 2026–2027
- **Encadré par** : Pr. BASMA SAAD
- **Réalisé par** : BELLAOUI BRAHIM · DAHKOUNE ZAKARIA · SANBOULI MOUNIR

> [!NOTE]
> Dans le cadre académique, l’application s’exécute localement sur poste Windows (port dédié `8070`, base isolée `ensiasd_erp`) et n’est pas déployée sur l’infrastructure de production de l’établissement.

---

## Fonctionnalités principales

- **Référentiel académique unifié** : 2 filières (`MGSI` et `SDBDIA`), 12 modules, 40 étudiants, 10 professeurs et année universitaire active (`2026–2027`).
- **Planification et détection de conflits (`RG-09` à `RG-11`, `RG-16` à `RG-20`)** : gestion des 12 séances hebdomadaires, 11 contrôles, 11 examens et 42 surveillances avec blocage serveur de tout chevauchement de professeur, de salle ou de filière.
- **Évaluations et calcul pondéré (`RG-03` à `RG-07`, `RG-15`, `RG-18`, `RG-19`)** : saisie bornée sur `[0, 20]`, distinction explicite de l’absence (`AB`) par rapport à zéro, verrouillage des notes finales calculées (`40 %` contrôle + `60 %` examen, configurable).
- **Intégration de quatre modules standard Odoo 20** : **Contacts** (`res.partner`, 50 fiches liées), **Calendrier** (`calendar.event`, 22 événements synchronisés), **Employés** (`hr.employee`, 10 enseignants classés par département) et **Portail** (`/my`, 40 comptes étudiants).
- **Tableaux de bord interactifs (OWL & Chart.js)** : indicateurs en temps réel par filière pour l’administration (`MGSI : 12,39 / 20`, `SDBDIA : 12,78 / 20`) et vue filtrée *Ma journée* pour chaque professeur.
- **Synthèse IA asynchrone des supports PDF (`RG-12` à `RG-14`)** : extraction textuelle locale (`pdfminer.six`), appel HTTPS en arrière-plan vers Google Gemini (`gemini-3.5-flash-lite`) sans transmission de données personnelles, puis relecture et publication obligatoires par l’enseignant.

---

## Trois profils utilisateurs

| Profil | Espace d’accès | Périmètre fonctionnel |
|---|---|---|
| **Administration scolarité** | Back-office complet | Gestion des référentiels, planification sans conflit, calcul groupé des notes finales (40/60), supervision des résumés IA et tableau de bord global. |
| **Professeur** | Espace Professeur | Tableau de bord *Ma journée*, consultation de ses séances et surveillances, saisie des notes de ses modules (finales verrouillées), dépôt PDF, lancement IA, vérification et publication. |
| **Étudiant** | Portail web `/my` | Consultation en lecture seule de son emploi du temps (`/my/emploi-du-temps`), de ses notes individuelles (`/my/notes`), des supports et des résumés publiés pour sa filière (`/my/supports`, `/my/resume/<id>`). |

---

## Technologies utilisées

- **Progiciel ERP** : Odoo 20.0 Community (Python 3.12, ORM, OWL 3, Chart.js, `ir.access`, Portail QWeb)
- **Base de données** : PostgreSQL 16 (instance locale isolée, base `ensiasd_erp` et base de tests `ensiasd_erp_test`)
- **Migration & données** : Python 3.11+, `openpyxl`, `pandas`
- **Intelligence artificielle** : Google Gemini (`gemini-3.5-flash-lite` via interface pluggable compatible OpenAI, extraction PDF avec `pdfminer.six`)

---

## Aperçus de l’application

| Tableau de bord Administration | Tableau de bord Professeur |
| :---: | :---: |
| <img src="docs/screenshots/v2/02_admin_dashboard.png" alt="Tableau de bord Administration" width="430" /> | <img src="docs/screenshots/v2/10_prof_dashboard.png" alt="Tableau de bord Professeur" width="430" /> |

| Relevé de notes — Portail étudiant `/my/notes` | Consultation du résumé IA publié — `/my/resume/5` |
| :---: | :---: |
| <img src="docs/screenshots/v2/17_etudiant_notes.png" alt="Portail étudiant - Mes notes" width="430" /> | <img src="docs/screenshots/v2/19_etudiant_resume_ia.png" alt="Portail étudiant - Résumé IA" width="430" /> |

---

## Architecture générale

L’architecture privilégie une intégration directe et isolée sur poste Windows natif, séparant clairement les accès utilisateurs, le serveur applicatif Odoo 20, la persistance PostgreSQL/filestore et le fournisseur IA externe :

<p align="center">
  <img src="docs/diagrams/02_architecture_generale.png" alt="Architecture technique ENSIASD-ERP" width="840" />
</p>

- **Couche applicative Odoo 20 (`127.0.0.1:8070`)** : instance locale dédiée (`dbfilter = ^ensiasd_erp$`, `list_db = False`) hébergeant le module personnalisé `ensiasd_school`, les quatre modules standard paramétrés (*Contacts*, *Calendrier*, *Employés*, *Portail*) et le portail web étudiant `/my`.
- **Persistance locale et stockage documentaire** : base PostgreSQL 16 isolée (`ensiasd_erp`, complétée par `ensiasd_erp_test` pour la recette) et *filestore* local pour les supports PDF (≤ 10 Mo), sans interaction avec les bases historiques ni avec le port `8069`.
- **Service IA externe (HTTPS)** : traitement asynchrone des résumés via **Google Gemini** (`gemini-3.5-flash-lite`) en utilisant une clé API stockée hors Git dans `.env`, avec transmission exclusive du texte pédagogique extrait (aucune donnée nominative d’étudiant) et validation humaine obligatoire avant publication.

Les détails complets de modélisation, la matrice des droits et les 20 règles de gestion sont documentés dans [docs/architecture/cadrage.md](docs/architecture/cadrage.md) et [docs/architecture/conception.md](docs/architecture/conception.md).

---

## Structure du dépôt

```text
.
├── Projets.pdf                        # Cahier des charges académique de référence
├── README.md                          # Présentation générale du projet
├── .env.example                       # Modèle des variables d'environnement (sans secret)
├── .gitignore                         # Règles d'exclusion Git (secrets, caches, filestore, logs)
├── addons/
│   └── ensiasd_school/                # Module Odoo 20 personnalisé (modèles, vues, portail, sécurité, IA, tests)
├── config/
│   ├── odoo_ensiasd.conf.example      # Modèle de configuration pour l'instance principale (port 8070)
│   └── odoo_ensiasd_test.conf.example # Modèle de configuration pour la base de tests (port 8099)
├── data/
│   ├── v2/                            # 7 classeurs Excel sources bruités (39 anomalies injectées)
│   ├── cleaned_v2/                    # Données nettoyées et normalisées au format CSV
│   ├── rejected_v2/                   # Lignes rejetées au nettoyage avec motifs documentés
│   └── reports/                       # Rapports JSON de profilage, nettoyage, réconciliation et import
├── migration/
│   ├── clean_and_profile_v2.py        # Profilage, normalisation, rejets et registre de réconciliation
│   └── import_ensiasd_v2.py           # Importation ORM idempotente dans Odoo et calcul des finales
├── scripts/
│   ├── setup_config.py                # Génération des fichiers .conf depuis .env et les modèles
│   ├── init_databases.ps1             # Initialisation des bases ensiasd_erp et ensiasd_erp_test
│   ├── start_instance.ps1             # Lancement de l'instance isolée (port 8070)
│   ├── run_tests.ps1                  # Exécution des 38 tests automatisés sur ensiasd_erp_test
│   ├── check_secrets.py               # Contrôle d'absence de secrets dans Git et son historique
│   ├── generate_excel_data_v2.py      # Génération reproductible des 7 fichiers Excel sources
│   ├── generate_supports_cours.py     # Génération des 3 supports PDF de démonstration
│   ├── setup_demo_users.py            # Création des comptes utilisateurs de démonstration
│   ├── run_real_ai_generation.py      # Génération réelle des 3 résumés sous Google Gemini
│   ├── generate_stats.py              # Extraction des statistiques consolidées du projet
│   ├── generate_diagrams.py           # Génération des 6 diagrammes SVG/PNG
│   └── generate_rapport_final_editorial.py # Script reproductible du rapport final (23 pages)
└── docs/
    ├── architecture/                  # Cadrage, conception et règles de gestion RG-01..RG-20
    ├── diagrams/                      # 6 diagrammes vectoriels (SVG et PNG)
    ├── evaluation_ia/                 # Résultats réels et grille d'évaluation des 3 synthèses Gemini
    ├── guides/                        # Guides d'installation, lancement, utilisation et déploiement
    ├── rapport/                       # Rapport académique final (23 pages) et ressources visuelles
    ├── screenshots/v2/                # Captures réelles des 3 profils et des 4 modules standard
    ├── stats/                         # Statistiques vérifiées en JSON (project_stats.json)
    └── supports_cours/                # 3 supports de cours PDF utilisés pour les tests IA
```

---

## Installation et lancement

### Prérequis
- Windows avec **Odoo 20.0** natif et **PostgreSQL 16** en cours d’exécution (environnement de référence : `C:\Program Files\Odoo 20.0.20261005`)
- **Python 3.11+** système avec `openpyxl` et `pandas` pour le pipeline Excel

### Procédure de démarrage

```powershell
# 1. Copier .env.example vers .env et renseigner les mots de passe PostgreSQL ainsi que ENSIASD_AI_API_KEY
Copy-Item .env.example .env

# 2. Générer la configuration locale et initialiser les deux bases dédiées
python -X utf8 scripts\setup_config.py
.\scripts\init_databases.ps1 -Modules "contacts,calendar,hr,portal,ensiasd_school"

# 3. Démarrer l'instance isolée sur http://localhost:8070
.\scripts\start_instance.ps1
```

Pour le détail complet et le dépannage, consulter [docs/guides/installation.md](docs/guides/installation.md) et [docs/guides/lancement.md](docs/guides/lancement.md).

### Comptes de démonstration (environnement local)

| Profil | Identifiant | Mot de passe | Périmètre |
|---|---|---|---|
| Administration scolarité | `admin.ensiasd` | `Admin2026!` | Back-office complet et tableau de bord |
| Professeur (`P001`, MGSI) | `a.elmansouri@ensiasd.uiz.ac.ma` | `Prof2026!` | Modules `MGS-101` et `MGS-103`, notes, supports et résumés IA |
| Professeur (`P006`, SDBDIA) | `n.lahlou@ensiasd.uiz.ac.ma` | `Prof2026!` | Module `SDB-203` et validation des résumés associés |
| Étudiant (`MGSI`) | `mohamed.alaoui@etu.ensiasd.uiz.ac.ma` | `Etu2026!` | Portail `/my` filtré sur la filière `MGSI` |
| Étudiant (`SDBDIA`) | `aya.sabri@etu.ensiasd.uiz.ac.ma` | `Etu2026!` | Portail `/my` filtré sur la filière `SDBDIA` |

---

## Migration des données

La reprise des 7 fichiers Excel (`data/v2/*.xlsx`) suit une chaîne reproductible et idempotente :

```powershell
# 1. Génération des 7 classeurs bruités (586 lignes brutes, 39 anomalies documentées)
python -X utf8 scripts\generate_excel_data_v2.py

# 2. Profilage, normalisation et rejets motivés -> data/cleaned_v2/, data/rejected_v2/, data/reports/
python -X utf8 migration\clean_and_profile_v2.py

# 3. Importation via l'ORM Odoo dans ensiasd_erp (via cmd < pour éviter le BOM PowerShell)
cmd /c "\"C:\Program Files\Odoo 20.0.20261005\python\python.exe\" \"C:\Program Files\Odoo 20.0.20261005\server\odoo-bin\" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < migration\import_ensiasd_v2.py"

# 4. Création des comptes de démonstration
cmd /c "\"C:\Program Files\Odoo 20.0.20261005\python\python.exe\" \"C:\Program Files\Odoo 20.0.20261005\server\odoo-bin\" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < scripts\setup_demo_users.py"
```

**Bilan vérifié de la réconciliation** : `586` lignes brutes &rarr; `16` rejets au nettoyage &rarr; `570` lignes nettoyées &rarr; `36` refus métier `RG-18` à l’import &rarr; `534` lignes sources importées (`438` notes de contrôle/examen + `197` notes finales calculées = `635` notes en base).

---

## Tests et vérifications

```powershell
# Exécution des 38 tests automatisés sur la base isolée ensiasd_erp_test
.\scripts\run_tests.ps1

# Contrôle d'absence de clés API ou secrets dans le dépôt et l'historique Git
python -X utf8 scripts\check_secrets.py
```

- **Tests automatisés** (`addons/ensiasd_school/tests/`) : **38 tests** (`18` règles métier, `13` sécurité des profils, `7` file asynchrone IA) — **0 échec, 0 erreur**.
- **Évaluation IA réelle** : 3 synthèses exécutées avec `gemini-3.5-flash-lite`, relues et vérifiées par le trinôme ([docs/evaluation_ia/grille_evaluation.md](docs/evaluation_ia/grille_evaluation.md)).
- **Statistiques consolidées** : [docs/stats/project_stats.json](docs/stats/project_stats.json).

---

## Documentation et rapport académique

- **Rapport académique final (23 pages)** : [docs/rapport/Rapport_Final_ERP_ENSIASD.pdf](docs/rapport/Rapport_Final_ERP_ENSIASD.pdf)
- **Guides complémentaires** : [installation](docs/guides/installation.md) · [lancement](docs/guides/lancement.md) · [utilisation](docs/guides/utilisateur.md) · [déploiement](docs/guides/deploiement_formation.md)
