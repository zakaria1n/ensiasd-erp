# Plan de déploiement et conduite du changement — ENSIASD-ERP (V2)

> Contexte : ce plan décrit le déploiement **cible** à l'ENSIASD Taroudant (Université Ibn Zohr). Dans le cadre de ce projet académique, le système fonctionne exclusivement en local sur une instance dédiée (`http://localhost:8070`, base `ensiasd_erp`) avec des données fictives.

## 1. Préparation de l'environnement cible

1. Serveur dédié (ou VM) avec Odoo 20 Community + PostgreSQL 16 et sauvegardes quotidiennes automatisées.
2. Séparation stricte des environnements : **test / recette** (`ensiasd_erp_test`) et **production** (`ensiasd_erp`).
3. Durcissement de la configuration : `list_db = False`, `dbfilter` explicite, workers adaptés, proxy inverse HTTPS, `admin_passwd` fort, secrets externes dans `.env` / variables système.
4. Déploiement du module `ensiasd_school` depuis le dépôt Git versionné (sans modification du cœur Odoo).
5. Paramétrage établissement : filières réelles (`MGSI`, `SDBDIA`, etc.), coefficients, année universitaire et identité visuelle officielle.

## 2. Reprise des données réelles

1. Collecte des 7 fichiers Excel source de la scolarité (figés en lecture seule).
2. Exécution du pipeline `migration/clean_and_profile_v2.py` → arbitrage humain des lignes rejetées (aucune correction silencieuse sur données ambiguës) → import ORM idempotent (`migration/import_ensiasd_v2.py`).
3. Contrôle de cohérence poste à poste : effectifs, absence de doublons, calcul des notes finales (40 % / 60 %).

## 3. Validation préalable (recette)

- Exécution des **38 tests automatisés** (`scripts/run_tests.ps1`) sur l'environnement de recette (`0 failed, 0 error(s)`).
- Recette métier des 3 profils (Administration, Professeur, Portail Étudiant `/my`) avec scénarios réels.
- Contrôle de non-exposition des secrets (`scripts/check_secrets.py`).

## 4. Sauvegardes et retour arrière

- Sauvegarde base PostgreSQL + filestore avant toute mise à jour ; rétention 30 jours.
- **Plan de retour arrière** : en cas d'anomalie bloquante au démarrage, maintien temporaire des feuilles Excel en lecture de secours et restauration de la sauvegarde de la veille.

## 5. Déploiement pilote

- Démarrage progressif sur 2 filières pilotes (`MGSI` et `SDBDIA`) durant un semestre.
- Point hebdomadaire sur les anomalies et ajustement des exports/vues sans double saisie.

## 6. Risques et parades

| Risque | Impact | Parade |
|---|---|---|
| Données Excel hétérogènes ou incomplètes | Retards de bascule | Profilage amont + registre de réconciliation tracé + rejets explicites |
| Résistance des enseignants au changement | Saisies tardives | Accompagnement court (1 h), dashboard « Ma journée » simplifié, calcul automatique des finales |
| Indisponibilité ou quota du fournisseur IA | Résumés en attente | Architecture pluggable (changement de fournisseur via configuration/ENV sans toucher au code), état `Erreur` + relance |
| Fuite accidentelle de clé API ou donnée personnelle | Non-conformité | Clés uniquement dans `.env`, interdiction d'inclure des noms d'étudiants dans les prompts IA |

## 7. Plan de formation et conduite du changement

| Public | Durée | Contenu principal | Support |
|---|---|---|---|
| Administration scolarité | 2 × 2 h | Gestion étudiants/professeurs, emplois du temps sans conflit, évaluations/surveillances, recalcul des notes finales, traitement des rejets de migration | `utilisateur.md` + atelier pratique |
| Professeurs (par filière) | 1 h + 30 min Q/R | Dashboard « Ma journée », saisie des notes, dépôt PDF, génération IA asynchrone, relecture humaine (`Marquer vérifié`) et publication | Fiche pratique + démonstration |
| Étudiants | 15 min (réunion de rentrée) | Accès portail `/my` : notes, emploi du temps daté, téléchargement des supports et lecture des résumés publiés | Guide 1 page |
| Administrateur technique | 1 jour | Configuration `.env`, sauvegardes, `start_instance.ps1`, exécution des 38 tests et contrôle secrets | `installation.md` + `lancement.md` |

## 8. Indicateurs de suivi après bascule

- 100 % des notes de contrôle et d'examen saisies dans Odoo (0 fichier Excel parallèle).
- 0 divergence sur les moyennes et notes finales calculées.
- ≥ 1 support publié avec résumé IA relu et validé par module sur la période pilote.
- Temps de génération IA constaté compatible avec l'usage courant (< 30 s avec `gemini-3.5-flash-lite`, relance possible en un clic).
