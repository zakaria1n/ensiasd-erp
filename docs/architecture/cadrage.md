# Cadrage et analyse des besoins — ENSIASD-ERP

## 1. Contexte et objectifs

L'ENSIASD Taroudant gère sa scolarité avec 7 fichiers Excel dispersés (étudiants,
professeurs, modules/filières, horaires, calendriers de contrôles et d'examens, notes).
Cette pratique génère des doublons, des formats incohérents, des pertes d'information et
ne permet ni contrôle d'accès ni automatisation. La direction souhaite un ERP Odoo
centralisant la scolarité et offrant aux étudiants des résumés de cours générés par IA.

**Objectifs du projet**
1. Centraliser les données de scolarité dans Odoo 20 avec des rôles et droits contrôlés.
2. Industrialiser la migration des fichiers Excel (nettoyage, rejets documentés, idempotence).
3. Développer un module personnalisé `ensiasd_school` couvrant les processus scolaires.
4. Intégrer une IA réelle de résumé de cours (dépôt → génération → vérification → publication).
5. Livrer un système testé, documenté, reproductible et démontrable.

## 2. Parties prenantes et acteurs

| Acteur | Rôle dans le système | Attentes |
|---|---|---|
| Direction de l'ENSIASD | Sponsor | Vision consolidée, fiabilité des données |
| Administration scolarité | Utilisateur principal | Saisie/consultation complète, indicateurs |
| Professeurs | Utilisateurs | Notes de leurs modules, supports, résumés IA, agenda |
| Étudiants | Bénéficiaires | Notes fiables, EDT, supports et résumés publiés |
| Équipe d'intégration (trinôme) | Réalisation | Livrable testé, reproductible, documenté |
| Enseignant du module | Évaluateur | Démarche ERP complète, rapport ≤ 25 pages |

## 3. Processus existants (AS-IS)

1. L'administration saisit les inscriptions dans `Etudiants.xlsx` (fichier partagé).
2. Les enseignements sont planifiés dans `Horaires_Enseignement.xlsx`, sans contrôle de
   conflit automatique.
3. Les calendriers de contrôles/examens circulent par courriel, mise à jour manuelle.
4. Les notes sont saisies dans `Notes.xlsx` ; la note finale est recalculée à la main ;
   aucune contrainte de domaine (notes > 20 rencontrées dans les données).
5. Les supports de cours sont diffusés par courriel/périphériques USB.
6. Les étudiants demandent leurs notes par courriel.

**Limites constatées** : fichiers dispersés et concurrents, pas de contrôle d'accès
(notes visibles par tous), formats incohérents (dates, téléphones), doublons
(matricules), valeurs manquantes, références cassées (professeur P099, module MGS-999),
pas d'historique ni de traçabilité, calculs manuels d'erreur-prone, aucune automatisation
des résumés de cours.

## 4. Processus cibles (TO-BE)

1. **Inscription** : l'administration crée l'étudiant (matricule unique contraint) dans
   Odoo ; contact et compte utilisateur générés.
2. **Planification** : séances en vue calendrier ; conflits prof/salle/filière bloqués
   à la saisie (RG-09).
3. **Évaluations** : contrôles/examens avec surveillants ; conflit de surveillance
   impossible (RG-10) ; événement d'agenda automatique pour les professeurs concernés.
4. **Notes** : saisie par chaque professeur sur SES modules uniquement (RG-05) ; notes
   bornées 0–20 (RG-03) ; note finale calculée par règle configurable (40/60) en un clic.
5. **Contenus** : le professeur dépose un support PDF, génère un résumé IA, le vérifie,
   le publie ; les étudiants de la filière le consultent (RG-14).
6. **Consultation** : chaque étudiant voit SON emploi du temps, SES notes, les contenus
   publiés de SA filière (RG-07, RG-14).

## 5. Besoins fonctionnels (extraits)

- Gérer filières, modules, étudiants, professeurs, séances, contrôles, examens,
  surveillances, notes, supports, résumés IA, années universitaires.
- Trois profils distincts (administration / professeur / étudiant) avec droits vérifiés
  au niveau serveur.
- Tableau de bord administratif avec indicateurs issus des données réelles.
- Recherche, filtres, regroupements, vues calendrier/kanban/pivot selon le domaine.
- Résumé IA : dépôt PDF textuel, extraction, segmentation des documents longs, appel
  modèle, persistance, vérification humaine, publication, consultation étudiante,
  gestion d'erreurs contrôlée.

## 6. Besoins non fonctionnels

- **Sécurité** : ACL + règles d'enregistrement + contraintes serveur ; aucun secret en base.
- **Qualité des données** : unicité (matricules, codes, références), domaines validés,
  intégrité référentielle (ondelete restrict/cascade réfléchis).
- **Maintenabilité** : conventions Odoo 20, module unique structuré, tests automatisés.
- **Reproductibilité** : scripts réexécutables, idempotence de l'import, seed déterministe.
- **Performance** : latence IA documentée (~2 min/segment) acceptable en usage différé.
- **Confidentialité** : aucune donnée personnelle envoyée au fournisseur IA (texte de
  cours uniquement) ; clés API hors base et hors Git.
- **Langue** : interface en français.

## 7. Contraintes

- Installation Odoo existante partagée : isolation stricte (instance dédiée port 8070,
  dbfilter, filestore séparé, services et bases existants intouchables).
- Délai module : 15 jours ; périmètre académique (données fictives réalistes).
- Pas de souscription payante ; fournisseur IA libre (API existante de l'utilisateur).
- Windows PowerShell comme environnement d'exécution.

## 8. Périmètre

**Inclus** : gestion scolaire décrite ci-dessus, migration des 7 fichiers, module custom
avec résumés IA, 3 profils, tests, documentation, rapport.
**Exclus** : inscription en ligne publique, paiement, gestion du personnel RH avancée,
OCR des PDF scannés, multi-établissements, application mobile.

## 9. Risques projet

| Risque | Probabilité | Impact | Parade |
|---|---|---|---|
| Spécificités Odoo 20 (API récemment changées) | Élevée (confirmée) | Retards | Lecture du code source installé, ajustements itératifs (Constraint, ir.access, res.groups.privilege) |
| Indisponibilité d'une clé IA | Moyenne | Fonctionnalité centrale dégradée | Architecture pluggable + erreurs contrôlées + test mock |
| Conflits d'horaire dans les données sources | Élevée | Rejets | Détection au nettoyage ET contrainte serveur |
| Dérive du périmètre | Moyenne | Retards | Périmètre figé au cadrage (section 8) |

## 10. Critères de réussite

Voir `docs/architecture/conception.md` : 20 règles de gestion (`RG-01` à `RG-20`) appliquées
côté serveur et couvertes par les 38 tests automatisés (`0 failed, 0 error(s)`).
