# Plan de déploiement et conduite du changement — ENSIASD-ERP

> Contexte : ce plan décrit le déploiement **cible** dans l'établissement. La réalisation
> du projet est restée, conformément au cadre autorisé, sur l'environnement local
> (instance dédiée port 8070). Aucun déploiement réel dans l'infrastructure de l'ENSIASD
> n'a été effectué.

## 1. Préparation de l'environnement cible

1. Serveur dédié (ou VM) avec Odoo 20 Community + PostgreSQL 16, sauvegardes automatiques.
2. Environnements séparés : **test** (recette), **production**. Aucun accès direct de
   développement à la production.
3. Configuration durcie : `list_db = False`, `dbfilter` explicite, workers adaptés,
   HTTPS par proxy inverse, limites mémoire, `admin_passwd` fort.
4. Module `ensiasd_school` déployé depuis le dépôt Git versionné (aucune copie manuelle).
5. Paramétrage établissement : filières/modules réels, années, départements HR, logo officiel.

## 2. Reprise des données réelles

1. Extraction des fichiers Excel réels de l'administration (les 7 types de fichiers).
2. Rejouer le pipeline : `migration/clean_and_profile.py` → revue humaine du rapport de
   nettoyage (les lignes rejetées sont arbitrées par l'administration, pas corrigées en
   silence) → import ORM → contrôle de qualité (comptages, échantillons, intégrité).
3. Congélation des sources : fichiers originaux archivés en lecture seule.

## 3. Validation préalable (recette)

- Rejouer les 31 tests automatisés sur l'environnement de test avec les données réelles.
- Recette métier par profil (scénarios du guide de démonstration) signée par :
  l'administration scolarité, 2-3 professeurs volontaires, représentants étudiants.
- Test de charge simple : saisie simultanée des notes en période de contrôle.

## 4. Sauvegardes et retour arrière

- Sauvegarde complète base + filestore avant chaque étape ; rétention 30 jours.
- **Plan de retour arrière** : en cas d'incident bloquant en production, restauration de
  la base de la veille et retour au fonctionnement Excel en parallèle pendant la résolution
  (l'ancien processus n'est arrêté qu'après la bascule confirmée).

## 5. Déploiement pilote

- Périmètre réduit : **2 filières** (les plus impliquées), 1 semestre.
- Saisie des notes des contrôles dans Odoo ; examens en double contrôle papier/Odoo.
- Point hebdomadaire anomalies (registre + gravité + correctif).
- Critères d'extension : zéro anomalie bloquante, satisfaction ≥ 3/5, données fiables
  (écarts Excel/Odoo = 0).

## 6. Risques et parades

| Risque | Impact | Parade |
|---|---|---|
| Qualité des données réelles pire que prévu | Migration retardée | Profilage en amont + arbitrages administratifs documentés |
| Résistance des enseignants | Adoption faible | Formation courte, accompagnement en salle des profs, « ambassadeurs » par filière |
| Pic de charge en période d'examens | Lenteurs | Dimensionnement workers, saisie étalée, suivi indicateurs |
| Dépendance au fournisseur IA | Résumés indisponibles | Architecture pluggable (provider interchangeable), mode dégradé clair, clé de secours |
| Perte de confiance après un incident | Retour Excel | Communication transparente + correctifs tracés + double contrôle temporaire |

## 7. Gestion des résistances

- Impliquer tôt les acteurs (ateliers de recette), montrer le gain concret
  (fin des doubles saisies, calcul automatique des finales).
- Période de **double fonctionnement maîtrisée** (Excel = source secondaire), arrêt
  progressif par étapes signées.
- Canal d'écoute : formulaire d'incidents + référent par filière ; traiter les irritants
  mineurs vite (ils font échouer les projets ERP plus que les gros).

## 8. Plan de formation

| Public | Durée | Contenu | Support |
|---|---|---|---|
| Administration scolarité | 2 × 2 h | Cycle complet : étudiants, emplois du temps, évaluations, notes finales, tableau de bord, rejets de migration | `utilisateur.md` + TP guidé |
| Professeurs (par filière) | 1 h + 30 min Q/R | Saisie des notes, dépôt de support, génération/vérification/publication du résumé IA, agenda | Fiche recto-verso + captures |
| Étudiants | 20 min (prérentrée) | Consulter notes/EDT/contrôles, supports et résumés publiés | Vidéo courte + guide d'une page |
| Administrateur technique | 1 jour | Sauvegardes/restauration, logs, clés IA, mises à jour du module, gestion des accès | `installation.md` + runbook |

## 9. Support et maintenance

- Niveau 1 : administration scolarité (questions d'usage).
- Niveau 2 : administrateur technique (comptes, accès, anomalies).
- Niveau 3 : équipe d'intégration (correctifs module, mises à jour).
- Routine : sauvegarde quotidienne testée mensuellement ; revue des accès chaque semestre ;
  mise à jour du module sur la base de test avant production.

## 10. Indicateurs de réussite

- 100 % des notes du semestre saisies dans Odoo (zéro double saisie).
- Écart Excel/Odoo = 0 sur un échantillon contrôlé.
- ≥ 1 support publié avec résumé IA vérifié par module et par semestre (cible réaliste).
- Délai moyen de génération IA < 3 min accepté par les professeurs.
- Tickets incidents < 5/semaine après 2 mois ; satisfaction utilisateurs ≥ 3,5/5.
