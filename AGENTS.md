# AGENTS.md — Instructions durables du projet ENSIASD-ERP

## Contexte
Projet de fin de module ERP : Système de gestion de l'ENSIASD Taroudant.
ERP Odoo 20 natif sur installation Windows existante (`C:\Program Files\Odoo 20.0.20261005`).
Équipe : BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR. Année universitaire 2026–2027.
Le cahier des charges académique est `Projets.pdf` (à la racine, ne jamais modifier).

## Informations d'environnement (auditées, lecture seule, 2026-12-13)
- Odoo 20.0.0 FINAL, source : `C:\Program Files\Odoo 20.0.20261005\server` (odoo-bin)
- Python bundle Odoo : `C:\Program Files\Odoo 20.0.20261005\python\python.exe` (3.12.3)
- PostgreSQL 16 : `C:\Program Files\Odoo 20.0.20261005\PostgreSQL\bin`, host localhost, port 5432, user `odoo`
- Services Windows existants (NE PAS ARRÊTER) : `odoo-server-20.0` (port 8069, PID via nssm), `PostgreSQL_For_Odoo`
- wkhtmltopdf : `C:\Program Files\Odoo 20.0.20261005\thirdparty\wkhtmltopdf.exe`
- Python système : 3.11.7 (openpyxl + pandas) → utilisé pour génération Excel et scripts migration
- Bases existantes (NE PAS TOUCHER) : `TP_zakaria`, `ensiasdt1`
- Bases du projet : `ensiasd_erp` (prod démo) et `ensiasd_erp_test` (tests)

## Contraintes absolues d'isolation (non négociables)
1. JAMAIS supprimer/modifier/consulter le contenu des bases `TP_zakaria` et `ensiasdt1`.
2. JAMAIS arrêter ou modifier les services `odoo-server-20.0` et `PostgreSQL_For_Odoo`.
3. JAMAIS réinstaller Odoo, installer Docker, ni modifier le code source d'Odoo.
4. JAMAIS modifier `C:\Program Files\Odoo 20.0.20261005\server\odoo.conf` (config globale).
5. L'instance du projet tourne sur port **8070** (http) / **8071** (longpolling) avec config dédiée `config/odoo_ensiasd.conf`.
6. Toutes les opérations ciblent explicitement `--database ensiasd_erp` (ou `ensiasd_erp_test` pour les tests).
7. `dbfilter` de l'instance dédiée = `^ensiasd_erp.*$`.
8. Aucune clé API dans le code source, Git, captures d'écran, logs ou rapport. Variables d'environnement uniquement (voir `.env.example`).
9. Données des supports de cours envoyées au fournisseur IA : pas de données personnelles (aucun nom d'étudiant).
10. Fichiers bruts Excel (`data/raw/`) : JAMAIS modifiés après génération.

## Conventions techniques
- Module personnalisé principal : `ensiasd_school` dans `addons/`.
- Conventions Odoo 20 : manifeste `__manifest__.py`, modèles dans `models/`, vues `views/`, sécurité `security/`.
- Interface en français. Identité graphique ENSIASD originale (pas de logo officiel non vérifié).
- Note finale configurable : 40 % contrôle + 60 % examen (proposition, pas une règle officielle).
- Scripts PowerShell/Python réexécutables dans `scripts/`, ciblant explicitement les bases du projet.
- Migration : Python système + openpyxl + pandas ; import via ORM Odoo (Odoo Shell), jamais de SQL direct sur les tables.
- IA : architecture pluggable (interface provider), implémentation principale = API compatible OpenAI (LLM Z.ai) ; aucun mock en production, mocks uniquement dans les tests automatisés et identifiés comme tels.

## Définition de la fin (résumé)
Voir `PROJECT_PLAN.md` (Definition of Done complète). Un travail n'est "terminé" que s'il est installé, exécuté, testé et prouvé (logs, captures, rapports).
