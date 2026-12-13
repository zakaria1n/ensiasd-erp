# FINAL_AUDIT.md — Audit final indépendant (2026-12-13)

Audit mené « comme un autre développeur chargé de contrôler la qualité du travail livré » :
chaque affirmation critique a été **revérifiée par des commandes réelles** le jour de la
livraison (résultats cités ci-dessous). Les anomalies détectées pendant l'audit ont été
corrigées avant la clôture.

## 1. Résultats des contrôles d'intégrité (exécution réelle)

| Contrôle | Commande / méthode | Résultat |
|---|---|---|
| Bases des anciens projets intactes | `pg_database` + tailles | `TP_zakaria` (91 Mo) et `ensiasdt1` (87 Mo) présentes, jamais ciblées par aucune commande du projet |
| Service Odoo historique | `netstat :8069` | Toujours LISTENING (PID 6336, inchangé depuis le début du projet) |
| Module installé (2 bases) | `ir_module_module` | `installed` sur ensiasd_erp ET ensiasd_erp_test |
| Secrets hors dépôt | grep de la clé complète sur tout le projet hors `.env`/logs | **0 occurrence** |
| 7 fichiers bruts présents | `ls data/raw/*.xlsx` | 7/7 |
| Rapport final | pypdf + rendu fitz | 12 pages ≤ 25, aucune page vide, garde/sommaire/sections/captures vérifiés visuellement |
| Tests automatisés | log d'exécution | `0 failed, 0 error(s) of 31 tests` (base ensiasd_erp_test isolée) |
| Instance projet | HTTP 8070 | Répond (302 → login) ; dbfilter ne propose que `ensiasd_erp` |
| Mots de passe dans le dépôt | grep | Uniquement les comptes de DÉMONSTRATION (README, guides, script d'installation des comptes) — choix assumé d'environnement académique local, documenté ; à changer avant toute mise en production |

## 2. Conformité au PDF (REQ-01 → REQ-26)

26/26 exigences **VALIDÉES** — matrice complète avec tests et preuves dans `TRACEABILITY.md`.
Deux réserves assumées, clairement identifiées :
- REQ-25 : l'évaluation pédagogique des résumés IA est une évaluation d'agent ; la
  confirmation humaine reste à recueillir.
- REQ-26 : le lien vers le dépôt distant est un placeholder à renseigner (le dépôt Git
  local est initialisé avec des commits descriptifs).

## 3. Fonctionnalités et logique métier

- 12 modèles métier cohérents (aucune duplication avec les objets standard : les
  professeurs pointent vers `hr.employee`, étudiants/professeurs vers `res.partner`,
  évaluations vers `calendar.event`).
- 14 règles de gestion implémentées au niveau serveur (contraintes SQL + contraintes
  métier + double contrôle ACL/domaine), toutes couvertes par un test.
- Formule de note finale configurable (paramètre système), explicitement présentée
  comme proposition non officielle.
- Workflow IA à 5 états avec erreurs contrôlées et fournisseur interchangeable.

## 4. Sécurité et permissions (revue indépendante)

- ACL `ir.access` : opérations minimales par groupe (`r`, `ru`, `cru`, `crud`) —
  pas de `crud` générique au-delà du besoin.
- Domaines d'enregistrement basés sur des champs de profil calculés (`res.users`).
- Double barrière sur les notes (domaine + `UserError` serveur) — testée avec des
  connexions utilisateurs réelles (`with_user`), pas seulement des boutons masqués.
- Points de vigilance pour la production (recommandations, non bloquants pour le
  cadre académique) : changer `admin_passwd` et les mots de passe de démo, passer
  `list_db = False`, HTTPS, exécution asynchrone de la génération IA.

## 5. Qualité des données et migration

- Sources brutes congelées ; nettoyage reproductible ; rejets motivés (16) ; corrections
  journalisées (6) ; aucune correction silencieuse d'ambiguïté (cas GI-II → décision par
  évidence du champ Groupe, documentée).
- Import ORM idempotent, ordre référentiel respecté, intégrité vérifiée après import
  (comptages + rapports JSON).

## 6. Qualité des interfaces

Recette visuelle navigateur complète (3 profils × parcours métier, 19 captures réelles).
Quatre anomalies détectées pendant cette recette ont été corrigées puis re-vérifiées :
champs calendrier non stockés, libellés techniques (`display_name`), badge d'état kanban,
action « Résumés IA » étudiant (`view_id` résiduel provoquant un refus de création).

## 7. Maintenabilité et reproductibilité

- Module unique structuré selon les conventions Odoo 20 ; service IA isolé et
  documenté ; tests unitaires dans le module.
- Tout est scripté : données (seed 42), nettoyage, import idempotent, comptes, tests,
  rapport. Les journaux d'exécution sont conservés dans `logs/`.
- Adaptations Odoo 20 documentées dans `PROGRESS.md` (utile à toute reprise du projet).

## 8. Documentation et rapport

- README, guides (installation, lancement, utilisateur, démonstration + Q&A,
  déploiement/formation), architecture (cadrage + conception), évaluation IA.
- Rapport final 12 pages (limite 25 respectée) : garde conforme (noms exacts,
  2026–2027, enseignant laissé « à compléter » sans invention), sommaire paginé,
  tableaux réels, 7 captures réelles, répartition prévisionnelle marquée comme telle,
  lien code source en placeholder.

## 9. Décisions de l'audit

- Aucune anomalie bloquante ou majeure restante.
- Réserves documentées (voir §2) : elles exigent une action humaine (trinôme /
  enseignant) et non un correctif logiciel.
- Recommandations production listées au §4 sans être imposées au cadre académique.

**Verdict : projet conforme au cahier des charges, livrable et démontrable.**
