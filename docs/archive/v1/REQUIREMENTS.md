# REQUIREMENTS.md — Exigences extraites du cahier des charges (Projets.pdf)

Le PDF a été lu intégralement (2 pages). Toutes les exigences explicites sont listées ci-dessous.
La matrice de traçabilité complète (exigence → implémentation → test → preuve) est dans `TRACEABILITY.md`.

## Exigences explicites du PDF

| ID | Exigence (texte PDF) | Priorité |
|----|---------------------|----------|
| REQ-01 | Projet : Système de gestion de l'ENSIASD Taroudant, trinôme, 15 jours, rapport PDF 25 pages max | Obligatoire |
| REQ-02 | Remplacer les fichiers Excel dispersés par un ERP Odoo centralisé | Obligatoire |
| REQ-03 | Centraliser : étudiants, professeurs, contrôles, examens, emplois du temps | Obligatoire |
| REQ-04 | Offrir aux étudiants un service de résumé de cours par IA | Obligatoire |
| REQ-05 | Constituer 7 fichiers Excel fictifs réalistes avec du bruit | Obligatoire |
| REQ-06 | Min : 30 étudiants, 8 professeurs, 10 modules, 2 filières | Obligatoire |
| REQ-07 | Fichier 1 Étudiants : identité, coordonnées, filière | Obligatoire |
| REQ-08 | Fichier 2 Professeurs : identité, coordonnées, modules enseignés | Obligatoire |
| REQ-09 | Fichier 3 Modules et filières : rattachements modules↔filières | Obligatoire |
| REQ-10 | Fichier 4 Horaires d'enseignement : emploi du temps des professeurs | Obligatoire |
| REQ-11 | Fichier 5 Calendrier des contrôles : par filière et module + profs surveillants | Obligatoire |
| REQ-12 | Fichier 6 Calendrier des examens : par filière et module + profs surveillants | Obligatoire |
| REQ-13 | Fichier 7 Notes : notes contrôles, examens et note finale par étudiant | Obligatoire |
| REQ-14 | Imperfections réalistes : doublons, formats incohérents, valeurs manquantes | Obligatoire |
| REQ-15 | Étape 1 : cadrage et analyse des besoins (acteurs, processus actuels, limites Excel, besoins fonctionnels/non fonctionnels) | Obligatoire |
| REQ-16 | Étape 2 : conception (choix modules Odoo, architecture, modèle de données, rôles et droits : administration, professeur, étudiant) | Obligatoire |
| REQ-17 | Étape 3 : au moins 3 modules Odoo standard utilisés et justifiés (exemples : Contacts, Employés, Calendrier, e-Learning) | Obligatoire |
| REQ-18 | Étape 4 : développement d'un module personnalisé absent d'Odoo standard | Obligatoire |
| REQ-19 | Étape 5 : migration (nettoyage, mapping, import, contrôle qualité : lignes rejetées et corrigées) | Obligatoire |
| REQ-20 | Étape 6 : tests et recette (scénarios et résultats) | Obligatoire |
| REQ-21 | Étape 7 : déploiement et conduite du changement (plan de formation, gestion des résistances) | Obligatoire |
| REQ-22 | Module custom minimum : fonction intelligente de résumé de cours (prof dépose le support, étudiant accède au résumé depuis Odoo) | Obligatoire |
| REQ-23 | Intégration IA réelle : bouton/action dans Odoo, résumé enregistré et consultable | Obligatoire |
| REQ-24 | Modèle IA libre (API ou local) ; justifier le choix, décrire la méthode de résumé | Obligatoire |
| REQ-25 | Évaluer la qualité des résultats sur quelques cours, préciser les limites | Obligatoire |
| REQ-26 | Rapport PDF ≤ 25 pages avec captures d'écran, tableau de répartition du travail, lien vers le code source | Obligatoire |

## Décisions laissées à notre initiative (PDF silencieux)
- Formule de note finale (choix : 40 % contrôle + 60 % examen, configurable)
- Fournisseur IA précis (choix : API compatible OpenAI, cf. DECISIONS.md)
- Interface interne Odoo vs portail (choix : 3 profils distincts internes, cf. DECISIONS.md)
- Quantités de données au-delà des minima (choix : 40 étudiants, 10 profs, 12 modules, 2 filières)
- Nom et structure du module (choix : `ensiasd_school`)
- Port, configuration, scripts d'automatisation (choix : 8070, config dédiée, scripts réexécutables)

## Exigences complémentaires du prompt Goal (renforcent le PDF)
- Isolation stricte des anciens projets (cf. AGENTS.md)
- Sécurité : ACL, Record Rules, comptes de démo distincts, tests de sécurité serveur
- UX professionnelle : menus par profil, tableau de bord avec indicateurs réels, vues calendrier/kanban
- Preuves : captures réelles, rapports de migration et de tests, audit final
