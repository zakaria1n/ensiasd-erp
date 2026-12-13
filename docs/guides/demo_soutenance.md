# Scénario de démonstration (soutenance) — ~15 minutes

Prérequis : instance lancée sur http://localhost:8070 (voir `lancement.md`),
données migrées et 3 résumés IA déjà publiés (voir `evaluation_ia`).

## 1. Le problème initial : 7 fichiers Excel dispersés (2 min)
Ouvrir `data/raw/Etudiants.xlsx` et `Notes.xlsx` : montrer les anomalies réelles
(doublon E2026005, téléphone international, dates jj.mm.aaaa, note 25/20, note « AB »,
étudiant fantôme E2026999, module GI-999). Citer le manifeste :
`data/reports/manifeste_anomalies.json` — 39 anomalies volontaires documentées.

## 2. La migration (2 min)
Ouvrir `data/reports/cleaning_report.json` + `data/reports/import_report.json` :
- 40 étudiants, 10 professeurs, 12 modules, 2 filières, 473 notes importées ;
- 16 lignes rejetées avec motif (ambiguës non corrigées silencieusement) ;
- 6 corrections documentées (ex. filière « GI-II » déduite du groupe S-G1 → SDIA2) ;
- 233 notes finales calculées par la règle 40/60 dans Odoo.

## 3. Espace administration (4 min)
Se connecter `admin.ensiasd` :
1. Accueil : kanban filières avec KPI réels (22/18 étudiants, moyennes calculées).
2. Étudiants : liste groupée par filière ; ouvrir E2026001 (contact créé automatiquement).
3. Emplois du temps : calendrier semaine du 9 mars 2026 — 12 séances sans conflit.
4. Contrôles (mars) puis Examens (mai) : calendriers + surveillants.
5. Notes : 706 enregistrements, finales = 0,4×contrôle + 0,6×examen (montrer un calcul).
6. Résumés IA : 3 résumés publiés ; ouvrir le détail (structure h3, fidélité au cours).

## 4. Espace professeur (3 min)
Se déconnecter, se connecter `a.elmansouri` :
1. Accueil : il ne voit que SES 2 séances (GI-101 lundi, GI-103 mercredi) — preuve
   visuelle des règles d'enregistrement.
2. Saisie des notes : 122 notes (2 modules) contre 706 pour l'admin.
3. Mes supports : son support UML, badge « Publié », 1 résumé.
4. Résumés IA : ouvrir le sien — montrer modèle, temps de génération, boutons
   (Régénérer/Dépublier) réservés au professeur.

## 5. Espace étudiant (2 min)
Se connecter `e2026001` :
1. Mes notes : **18/18** notes — uniquement les siennes.
2. Résumés IA : **1 seul** résumé (UML, filière GI2) — pas les résumés SDIA2.
3. Ouvrir le résumé : lecture seule, aucun bouton d'action.

## 6. Sécurité et tests (1 min)
- Montrer `TRACEABILITY.md` (RG-01 → RG-14) et `logs/tests_run11.log` :
  31 tests, 0 échec (règles métier + sécurité serveur avec `with_user`).
- Rappeler : bouton masqué ≠ sécurité — les tests vérifient les accès directs
  (`AccessError`/`UserError` serveur).

## 7. Génération IA en direct (1 min, optionnel)
Dans l'espace professeur : déposer un nouveau PDF (docs/supports_cours), cliquer
« Générer le résumé » → état « En génération » → « À vérifier » (~2 min avec
mistral-large). Nécessite `ENSIASD_AI_API_KEY` dans `.env`.

---

# Questions probables de l'enseignant et réponses

**Q1. Pourquoi une note finale calculée dans Odoo plutôt qu'importée depuis Excel ?**
La colonne « note finale » d'Excel était redondante et source d'incohérences. La règle
métier (40 % contrôle + 60 % examen, non officielle — le PDF ne la fixe pas) vit dans le
système : recalcul en un clic, coefficient configurable (`ensiasd_school.final_weight_control`),
plus de divergence possible entre Excel et l'ERP.

**Q2. Comment garantissez-vous qu'un professeur ne modifie pas les notes d'un autre ?**
Trois niveaux : ACL `ir.access` (professeur : `ru` sur ensiasd.note), règle de domaine
`[('module_id','in', user.ensiasd_professeur_id.module_ids.ids)]`, et contrôle serveur
dans `create/write` de `ensiasd.note` (RG-05) qui lève `UserError` même si un accès
détourné contournait la vue. Test automatisé `test_rg05_*`.

**Q3. Comment un étudiant est-il empêché de voir les notes des autres ?**
ACL lecture seule + règle `[('etudiant_id.user_id','=',user.id)]`. Prouvé en test
(`test_rg07_*`) et à l'écran : 18/18 notes.

**Q4. Le résumé IA est-il réel ? Où est la clé ?**
Oui : extraction `pdfminer.six` → prompt structuré → API chat/completions (mistral-large,
endpoint NVIDIA NIM testé le 2026-12-13, 3 résumés générés en 101–146 s). La clé vit
uniquement dans `.env` (gitigné), jamais en base, code, captures ou rapport. Traité
comme donnée non fiable : le prompt système interdit au modèle de suivre des
instructions cachées dans le document.

**Q5. Et si le fournisseur IA tombe ?**
États machine (`en_generation` → `erreur` + message) : échec authentifié (401), quota (429),
timeout et réseau sont interceptés et affichés ; bouton « Retenter ». Testé unitairement
(timeout simulé, clé absente).

**Q6. Pourquoi Contacts, Calendrier et HR ?**
Contacts : chaque étudiant/professeur obtient un `res.partner` (messagerie, abonnements,
pièces jointes) — 50 contacts créés à la migration. Calendrier : chaque contrôle/examen
génère un `calendar.event` partagé aux surveillants (22 événements). HR : chaque
professeur obtient une fiche `hr.employee` (10 employés), base d'une future gestion RH.
Les trois participent réellement au processus, pas juste installés.

**Q7. Comment gérez-vous les doublons à la migration ?**
Unicité par clé métier (matricule, code module, référence d'évaluation) : contrainte SQL
`UNIQUE` côté Odoo ET dédoublonnage au nettoyage (première occurrence conservée, suivante
rejetée avec motif). L'import ORM est idempotent (rejouable sans duplication).

**Q8. Pourquoi 3 groupes internes et pas un portail web ?**
Le portail limite la richesse (pas de vues calendrier/pivot KPI, UX restreinte) et la
consigne impose 3 profils réellement séparés. Les groupes internes + règles donnent la
séparation forte avec l'ergonomie complète d'Odoo.

**Q9. Que se passe-t-il si deux surveillances se chevauchent ?**
Contrainte métier sur `ensiasd.surveillance` et sur les évaluations (RG-10) : ValidationError
à la création ET lors de la synchronisation. Testé (`test_rg10_*`) et rencontré réellement
pendant la migration (ligne rejetée au nettoyage après détection serveur).

**Q10. Reproductibilité ?**
Tout est scripté : génération des Excel (seed 42), nettoyage, import idempotent, comptes,
tests. `PROJECT_PLAN.md` + `PROGRESS.md` + journaux dans `logs/` documentent chaque étape.
