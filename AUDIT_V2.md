# AUDIT_V2.md — Audit indépendant de la V1 (2026-12-13)

Posture : relecture critique de la V1 « comme un autre développeur chargé de contrôler la
qualité ». Chaque affirmation critique de la V1 a été **revérifiée par une preuve indépendante**
(requêtes SQL en lecture seule, sondes Odoo Shell sans commit, rejoue des tests, lecture du
code source et des rapports, inspection des objets Git). Les scripts de sonde sont conservés
dans `audits/` (`probe_v1.py`, `probe_v1_b.py`) et rejouables.

Légende gravité : **C** critique · **M** majeure · **m** moyenne · **i** mineure.
État final : ⬜ à traiter · 🔧 en cours · ✅ corrigé (avec test de validation) · 📝 documenté sans correctif · ⏸ reporté.

---

## 0. Vérification des chiffres annoncés par la V1

| Affirmation V1 | Preuve indépendante | Verdict |
|---|---|---|
| 40 étudiants, 10 professeurs, 12 modules, 2 filières | `count(*)` tables `ensiasd_*` : 40 / 10 / 12 / 2 | ✅ exact |
| 706 notes | `ensiasd_note` : 706 = 235 contrôle + 238 examen + 233 finale | ✅ exact |
| 233 notes finales calculées | 240 paires (étudiant, module) − 7 paires incomplètes = 233 ; 0 finale incohérente avec la formule 40/60 | ✅ exact, mais **non expliqué** (voir A-09) |
| 39 anomalies dans les fichiers sources | `manifeste_anomalies.json` : 39 entrées | ✅ nombre exact, **registre inutilisable** (voir A-07) |
| 16 (livraison) ou 17 (rapport) rejets | `cleaning_report.json` : `total_rejets = 17`, liste = 17, somme du tableau = 17 | ❌ **17 est exact** ; « 16 » est une statistique périmée (A-02) |
| 31 tests réussis | 31 méthodes de test ; sur base **fraîche** : 0 failed, 0 error ; rejouées sur la base existante : 0 failed, **3 errors** (`tearDownClass`, ramasse-miettes de fichiers Windows) | ⚠️ reproductible seulement sur base neuve (A-10) |
| 34 entrées de contrôle d'accès | `ir.access` sur modèles `ensiasd.%` : 34 (15 avec domaine) | ✅ exact |
| 14 règles de gestion | seules RG-01→05 et RG-09→11 sont citées dans le code ; RG-06/07/08/12/13/14 n'existent que dans la documentation | ⚠️ référentiel non unifié (A-06) |
| 3 résumés IA publiés | 3 enregistrements `publie`, modèle `mistralai/mistral-large-4-1t-a52b`, 101–146 s, 5 messages chatter chacun | ✅ exact ; **« vérifié par » = OdooBot** (A-17) |
| 19 captures d'écran | 20 fichiers PNG dont 1 hors périmètre (application Discuss) | ✅ 19 pertinentes |
| Anciennes bases et service préservés | `TP_zakaria` (91 Mo) et `ensiasdt1` (87 Mo) présentes ; service 8069 PID inchangé | ✅ exact |

---

## 1. Anomalies confirmées

| ID | Gravité | Description | Origine | Preuve | Cause racine | Correction proposée | Test de validation | État |
|---|---|---|---|---|---|---|---|---|
| A-01 | M | Nom d'établissement erroné sur la page de garde : « École Nationale des Sciences Appliquées d'Ingénierie — Taroudant ». Nom officiel (site institutionnel ensiasd.uiz.ac.ma) : « École Nationale Supérieure de l'Intelligence Artificielle et Sciences des Données de Taroudant », Université Ibn Zohr | rapport | texte p.1 du PDF V1 | intitulé développé par inférence de l'acronyme, sans vérification de source | corriger rapport, prompt IA (« école d'ingénieurs »), documents | `grep` des anciennes formes = 0 ; revue page de garde | ⬜ |
| A-02 | M | Contradiction 16 / 17 rejets | rapport + livraison | `cleaning_report.json` = 17 ; « 16 » dans FINAL_AUDIT.md, PROGRESS.md (×2), demo_soutenance.md | statistique recopiée à la main depuis une exécution antérieure (avant ajout de la détection RG-10 au nettoyage : 16 → 17) | source unique `project_stats.json` générée ; documents produits à partir de cette source | script de cohérence doc/rapport | ⬜ |
| A-03 | M | 4 anomalies de recette annoncées dans la livraison, 2 dans le rapport | rapport + test | historique des corrections V1 (logs update_module5→11) | historique non tracé | historique reconstitué (§3) | revue croisée | ⬜ |
| A-04 | M | Incohérence chronologique : année 2026-2027 mais séances ancrées sur la semaine du 9 mars 2026, contrôles 16–27/03/2026, examens 25/05–05/06/2026 | données + interface + rapport | `_compute_calendrier` (base `datetime(2026,3,9)`) ; captures 05–07 ; dates des Excel | ancrage arbitraire pour la vue calendrier ; jeu de données non aligné sur l'année déclarée | jeu de données V2 sur le S1 2026-2027, séances datées réelles | contrôles de bornes de dates en base | ⬜ |
| A-05 | M | Contexte présenté comme un fait établi (« L'ENSIASD gère aujourd'hui… », « La direction souhaite… ») alors que le sujet pose une hypothèse (« En admettant que… ») | rapport | p.3 du PDF V1 | rédaction hâtive | reformulation en étude de cas simulée | relecture | ⬜ |
| A-06 | M | RG-04 incohérente : « UNIQUE couple (RG-04) » dans le tableau du modèle de données vs « cohérence filière » dans le tableau des règles ; codes RG absents du code pour 6 règles | rapport + code + test | PDF p.4–5 ; `grep RG-..` dans `models/` | pas de référentiel unique | référentiel RG-01→RG-20 aligné code, messages, tests, docs | `grep` + matrice de traçabilité | ⬜ |
| A-07 | M | Manifeste des anomalies inexploitable : numéros de ligne faux ou de conventions mixtes (Horaires « L25–L27 » alors que les lignes sont 14–16), pas de colonne ni de valeur initiale, pas de décision de traitement ; le lien 39 anomalies → corrections/rejets n'est pas expliqué (les normalisations ne sont pas journalisées) | données | lecture du manifeste et de `clean_and_profile.py` | manifeste déclaratif écrit à la main dans le générateur, registre non produit par détection | registre exhaustif produit par **détection** sur les fichiers, une ligne par anomalie, décision et motif | registre = 39 lignes, chaque ligne retrouvée dans le fichier | ⬜ |
| A-08 | m | Corrections non justifiées ou silencieuses : email manquant → email généré avec un motif différent des autres (`e2026xxx@` au lieu de `prenom.nom@`) ; coefficient manquant → 1 par défaut sans arbitrage ; surveillant inconnu P099 ignoré ; casse/espaces/dates normalisés sans journal | données | `clean_and_profile.py`, `cleaning_report.json` | absence de classification des traitements | 5 catégories (normalisation, correction auto fiable, arbitrage humain, rejet partiel, rejet complet) + fichier d'arbitrage | rapport de nettoyage par catégorie | ⬜ |
| A-09 | i | Effet de bord non expliqué : 3 anomalies « référence incorrecte » **remplacent** des valeurs légitimes → 3 paires (étudiant, module) perdent une note réelle (E2026020/IL-103, E2026013/IL-103, E2026017/IL-104) → 7 paires incomplètes, d'où 233 finales | données | requête SQL des paires incomplètes | injection par mutation | comportement conservé (réaliste) mais **documenté** dans le registre | registre | ⬜ |
| A-10 | m | « 31 tests, 0 erreur » non reproductible sur la base de test existante : 0 failed, 3 errors en `tearDownClass` (`PermissionError` / `AssertionError` sur fichiers `.__gc` du ramasse-miettes, spécifique Windows) | test | `backups/v1/tests_v1_replay.log` | résidus de fichiers `.gc` entre deux exécutions | lanceur de tests qui nettoie les résidus et recrée la base pour les runs officiels | 2 exécutions successives sans erreur | ⬜ |
| A-11 | **C** | Un **étudiant** (utilisateur interne) lit **66/66 partenaires** (emails et téléphones de tous les étudiants et professeurs) et les 10 fiches employé | sécurité | sonde `probe_v1.py` | étudiants = utilisateurs internes (`base.group_user`) ; aucune restriction sur les modèles standard | étudiants = utilisateurs **portail** (aucun accès au backend, aucune application standard) | tests serveur + HTTP | ⬜ |
| A-12 | M | Un professeur peut **modifier une note finale calculée** (`write valeur`) | code | sonde : « prof modifie une note FINALE existante → OK » | aucune protection du type `finale` | finales en lecture seule hors du calcul système | test unitaire | ⬜ |
| A-13 | M | Un professeur **ne peut pas créer de note** (ACL `ru` sans `create`) → saisie impossible pour un nouveau couple étudiant/évaluation | code + sécurité | sonde (AccessError) ; `ir.access.csv` | ACL incomplète | `cru` pour le groupe professeur + garde serveur RG | test de création par un professeur | ⬜ |
| A-14 | M | Conflits d'évaluations acceptés : même salle, même filière, même professeur **responsable** au même créneau ; surveillance simultanée à un enseignement du professeur ; examen dans une salle occupée par une séance ; évaluation datée de 2015 | code | sonde `probe_v1_b.py` (6 créations acceptées) | RG-10 limitée aux surveillants et au modèle « frère » | règles unifiées de conflits (séances ↔ évaluations) + période académique | tests unitaires des 7 cas | ⬜ |
| A-15 | m | Notes non liées aux évaluations (`controle_id`/`examen_id` renseignés : 0/706) ; aucune vérification que la note correspond à une évaluation passée | code | requête SQL | modèle V1 minimaliste | liaison note ↔ évaluation + règle de date | test | ⬜ |
| A-16 | M | Duplications d'identité : E2026001 → 2 partenaires (fiche 206 + compte 253) ; P001 → **3** partenaires (fiche 186, contact employé 187, compte 252) ; aucune synchronisation contact ↔ étudiant/professeur | code + données | sonde | création indépendante des fiches | identité unique : un seul partenaire par personne, partagé par la fiche, l'employé et le compte | test d'unicité et de synchronisation | ⬜ |
| A-17 | m | « Vérifié par » = **OdooBot** (compte technique) pour les 3 résumés : l'étape de vérification n'a pas été réalisée avec un compte professeur | IA + données | champ `verifie_par` | génération lancée en shell superutilisateur | cycle réel avec le compte professeur (vérification puis publication par `a.elmansouri`) | capture + champ | ⬜ |
| A-18 | m | Champs techniques d'un résumé modifiables par un professeur via RPC (`modele_utilise`, `verifie_par`, `etat`) ; `calculer_notes_finales` appelable par un professeur | sécurité | sonde | champs « readonly » non protégés côté serveur ; méthodes sans garde | gardes sur `write` et sur les méthodes | tests | ⬜ |
| A-19 | **C** | Secrets en clair dans des fichiers **suivis par Git** : `scripts/init_databases.ps1` (mot de passe PostgreSQL), `scripts/setup_config.py` (mots de passe PostgreSQL et mot de passe maître par défaut) | git | `git grep` (occurrences confirmées, valeurs non reproduites) | valeurs par défaut codées en dur | lecture exclusive depuis `.env` ; aucun secret dans le dépôt | `scripts/check_secrets.py` = 0 | ⬜ |
| A-20 | **C** | Objets Git **inatteignables** conservant un commit contenant la config (mot de passe) et 177 fichiers du filestore (commits amendés `41e5f76`, `9e6ef4d`) | git | `git fsck --unreachable`, `git ls-tree` | `--amend` n'efface pas les objets ; `.gitignore` n'agit pas sur l'historique | `reflog expire` + `gc --prune=now` (dépôt local sans distant) ; rotation du mot de passe maître | `git fsck` + recherche dans tous les objets | ⬜ |
| A-21 | m | Configuration d'instance trop large : `dbfilter = ^ensiasd_erp.*`, `db_name` vide, `list_db = True` (gestionnaire de bases exposé), pas de `http_interface` | config | `config/odoo_ensiasd.conf` | modèle copié sans durcissement | filtre strict, base unique, `list_db = False`, écoute 127.0.0.1, config de test distincte | revue + test HTTP | ⬜ |
| A-22 | m | Défauts éditoriaux du rapport : sommaire faux (4.1 → p.8, titre orphelin en p.5) ; pages 6–7 presque uniquement des images ; paragraphe mal espacé (p.5) ; légende séparée de son tableau (tableau 2 en p.8, légende p.9) ; « 706 enregistrements importés » inexact (473 importés + 233 calculés) | rapport | PDF V1 | générateur V1 sommaire | générateur V2 (titres/liés, sauts maîtrisés, chiffres issus de la source unique) | contrôle visuel page par page | ⬜ |
| A-23 | m | Preuve erronée : « capture 18bis » citée (inexistante) comme refus d'accès ; il s'agissait d'un **bug** (action ouvrant un formulaire de création) | rapport + test | PDF p.10 ; historique V1 | erreur d'interprétation | matrice de recette avec preuves réelles | revue | ⬜ |
| A-24 | m | Assertions faibles : `test_rg05_…` accepte `UserError` **ou** `AccessError` (ne prouve pas la 2ᵉ barrière annoncée) ; RG-01/02/03/12 utilisent `assertRaises(Exception)` | test | `tests/test_school_models.py`, `test_security.py` | tests écrits vite | exceptions typées + tests de la barrière serveur isolée | relecture + exécution | ⬜ |
| A-25 | m | Moyenne générale d'une filière = moyenne **simple** des notes finales (coefficients ignorés) : GI2 12,405 vs 12,390 pondérée ; SDIA2 13,019 vs 12,854 | code | sonde (`_compute_effectifs`) | règle non définie | moyenne pondérée par les coefficients, règle documentée | test numérique | ⬜ |
| A-26 | m | Affirmations non vérifiées : « aucun modèle local exploitable » (machine 31 Go RAM, 12 threads, aucun runtime testé) ; « mistral-large fiable, réponses de qualité » sur un seul essai court ; « comparaison » = disponibilité et délais seulement | rapport | PDF §5.1 ; `systeminfo` | conclusion tirée sans mesure | reformulation honnête (choix de faisabilité) ; comparaison limitée réelle si possible | — | ⬜ |
| A-27 | m | Évaluation IA 4,6/5 sans méthode ni preuves ; « absence d'hallucinations 5/5 » présenté comme certain | rapport | PDF §7.2 | auto-évaluation déclarative | évaluation outillée (couverture de concepts mesurée, répétitions, temps) + grille humaine vierge | rapport d'évaluation | ⬜ |
| A-28 | m | Exigence du sujet « lien vers le code source » non finalisée (placeholder) mais classée « VALIDÉE » | rapport + traçabilité | TRACEABILITY.md, FINAL_AUDIT.md | états surévalués | état « EN ATTENTE D'ACTION HUMAINE » explicite | matrice V2 | ⬜ |

## 2. Faiblesses de conception (fonctionnellement génantes, non « bugs »)

| ID | Gravité | Constat | Preuve | Décision V2 | État |
|---|---|---|---|---|---|
| B-01 | M | Séances récurrentes stockées avec un ancrage arbitraire : pas de dates réelles, pas de période, pas d'emploi du temps daté | `ensiasd_seance.py` | séances **datées** (occurrences réelles du semestre) + planificateur de créneau hebdomadaire | ⬜ |
| B-02 | M | Étudiants = utilisateurs internes → interface d'administration filtrée, accès aux applications standard | sonde | **portail étudiant** (module Portail standard, déjà installé) | ⬜ |
| B-03 | m | Aucun cycle de vie des évaluations (annulation) ; événement d'agenda non testé à la suppression | code | état `planifié` / `annulé` + suppression propre de l'événement | ⬜ |
| B-04 | M | Génération IA **synchrone** : la requête HTTP et l'écran restent bloqués 1,7–2,5 min | `ensiasd_resume.py` | génération **asynchrone** (`ir.cron` + `_trigger`), états d'attente | ⬜ |
| B-05 | m | Pas d'état « en attente », pas de protection contre les générations concurrentes du même document | code | verrou par transition atomique + refus des demandes dupliquées | ⬜ |
| B-06 | M | Interfaces trop génériques : pas de page d'accueil par profil (admin = kanban filières, professeur/étudiant = vue calendrier), calendriers sans code couleur, formulaires standard, libellés techniques | captures V1 | tableaux de bord OWL (admin, professeur), portail étudiant, calendriers lisibles | ⬜ |
| B-07 | M | Module Employés superficiel : une fiche employé créée par professeur, aucun usage | code | départements = filières, fiche employé enrichie (modules, séances), annuaire | ⬜ |
| B-08 | M | Un **professeur** lit 66/66 partenaires : contournement de la restriction « étudiants de ses filières » via Contacts | sonde | restriction globale `res.partner` dépendante de l'utilisateur | ⬜ |
| B-09 | i | Actions serveur sans contrôle d'accès explicite (`action_creer_utilisateur`, `calculer_notes_finales`) | sonde (refus incident) | `check_access` explicites | ⬜ |
| B-10 | i | Support sur un module non enseigné refusé pour une raison incidente (champ calculé), pas par une règle | sonde | RG explicite | ⬜ |
| B-11 | M | Rapport : aucun diagramme, pas de Gap Analysis, pas de catalogue de besoins, pas de planning/Gantt, conduite du changement en un paragraphe | PDF V1 | 8 diagrammes + chapitres dédiés | ⬜ |
| B-12 | i | Action « Statistiques des notes » sans filtre par défaut → risque de mélange contrôle/examen/finale dans le pivot | `ir.actions.act_window` | filtre « notes finales » par défaut | ⬜ |

## 3. Historique réel des anomalies de recette V1 (reconstitution)

| # | Nature | Anomalie | Correction V1 | Classification |
|---|---|---|---|---|
| 1 | bug application | Vue calendrier en erreur (« Field has no SQL representation ») : champs d'ancrage non stockés | `store=True` | bug corrigé |
| 2 | bug application | Libellés techniques `ensiasd.seance,37`, `ensiasd.etudiant,121` | champs `name` / `_compute_display_name` | bug corrigé |
| 3 | bug application | Badge kanban « Brouillon » sur un support publié | template corrigé | bug corrigé |
| 4 | bug application | Action « Résumés IA » étudiant ouvrant un formulaire de création → « Erreur d'accès » (cause : `view_id` résiduel) | `view_id` réinitialisé | bug corrigé |
| 5 | amélioration | Page d'accueil par défaut = application Discuss | `action_id` par profil | amélioration, pas un bug |
| — | automatisation | Boutons de calendrier/menus injoignables par le pilote navigateur (timeout de localisateurs), pages blanches après navigation par URL d'action | non corrigé à l'époque | **incidents d'automatisation**, non comptés comme bugs ; à retester en V2 par navigation normale |

## 4. Améliorations souhaitables (hors anomalies)

- OCR local pour les PDF scannés (Tesseract 5.4 détecté sur la machine, sans modèle français).
- Visualisations métier (répartition, moyennes, échéances) dans le tableau de bord.
- Lecture pédagogique des résumés (portail), repères de pages sources, protection renforcée contre les instructions cachées.
- Comparaison limitée de modèles sur un même support.

## 5. Hypothèses restant à vérifier en V2

| ID | Hypothèse | Statut |
|---|---|---|
| D-01 | Nom officiel et rattachement de l'école | **vérifié** sur le site institutionnel (ensiasd.uiz.ac.ma) : « École Nationale Supérieure de l'Intelligence Artificielle et Sciences des Données de Taroudant », Université Ibn Zohr ; filières publiées : SDBDIA, SITCN, IL, MGSI, DEIS |
| D-02 | L'indisponibilité des autres modèles (glm-5.3-flash : timeout ; kimi : 503) n'a été constatée qu'une fois chacun | à retester lors de la comparaison |
| D-03 | La segmentation n'a jamais été exercée sur un vrai document long | à tester |
| D-04 | Comportement des pièces jointes pour un utilisateur **portail** | à tester |
| D-05 | Les 3 erreurs `tearDownClass` disparaissent après nettoyage des `.__gc` | à tester |

## 6. Ce que la V1 a fait correctement (conservé en V2)

Isolation stricte des anciens projets ; import par l'ORM, idempotent en création ; rejets motivés plutôt que corrections silencieuses ; intégration IA réelle avec fournisseur interchangeable ; 28 méthodes de test métier pertinentes ; refus effectifs côté serveur pour la lecture croisée des notes, des supports et des pièces jointes.
