# PROJECT_PLAN.md — Plan d'exécution détaillé

## Phase 0 — Cadrage (fait)
- [x] Lecture intégrale du PDF + extraction exigences (REQUIREMENTS.md)
- [x] Audit lecture seule installation Odoo (AGENTS.md §Environnement)
- [x] Matrice de traçabilité (TRACEABILITY.md, maintenue à jour en continu)
- [ ] Analyse fonctionnelle complète (cadrage AS-IS/TO-BE) → docs/architecture/

## Phase 1 — Données existantes (7 Excel bruits)
- [ ] Générateur Python (`scripts/generate_excel_data.py`) : 40 étudiants, 10 profs, 12 modules, 2 filières
- [ ] Anomalies injectées volontairement (doublons, casse, espaces, formats dates/téléphones, valeurs manquantes, refs cassées, notes invalides)
- [ ] 7 fichiers dans `data/raw/` + congélation (lecture seule logique)
- [ ] Profilage des données (`migration/profile_data.py`) → `data/reports/`

## Phase 2 — Conception
- [ ] Architecture fonctionnelle + technique (docs/architecture/)
- [ ] Modèle de données (MCD/MLD) + cardinalités + contraintes
- [ ] Matrice des droits (4 rôles : admin, prof, étudiant, groupe externe si besoin)
- [ ] Règles de gestion (RG-01..RG-14)

## Phase 3 — Infrastructure Odoo isolée
- [ ] `config/odoo_ensiasd.conf` : port 8070/8071, dbfilter ^ensiasd_erp.*, filestore dédié, addons_path projet
- [ ] Création base `ensiasd_erp` (+ `ensiasd_erp_test`) via odoo-bin sans toucher aux autres bases
- [ ] Script `scripts/start_instance.ps1` (lancement instance dédiée)
- [ ] Installation modules standard : contacts, calendar, hr (justifiés) + website_slides évalué

## Phase 4 — Développement `ensiasd_school`
- [ ] Modèles : ensiasd.filiere, ensiasd.module, ensiasd.etudiant, ensiasd.professeur, ensiasd.seance, ensiasd.controle, ensiasd.examen, ensiasd.surveillance, ensiasd.note, ensiasd.support, ensiasd.resume_ia, ensiasd.annee
- [ ] Contraintes serveur (SQL constraints + _constraints logiques) : matricule unique, note 0–20, conflits horaires/surveillance, dates cohérentes
- [ ] Formule note finale configurable (paramètre système)
- [ ] Sécurité : 3 groupes (ENSIASD Admin / Professeur / Étudiant), ir.model.access, record rules (notes : étudiant voit les siennes ; prof : ses modules)
- [ ] Vues : formulaires, listes, calendrier (séances/contrôles/examens), kanban (supports), pivot/graph (notes), filtres
- [ ] Menus distincts par profil + tableau de bord admin (KPI réels)
- [ ] Workflow IA : dépôt support → extraction pdfminer → segmentation → appel LLM (provider pluggable) → résumé enregistré → vérification/publication → consultation étudiant
- [ ] Tests unitaires Odoo dans tests/ (règles de gestion + sécurité)

## Phase 5 — Migration
- [ ] `migration/clean_*.py` : nettoyage reproductible → data/cleaned/ + rejected/ + motifs
- [ ] Mapping colonnes Excel ↔ champs Odoo (docs/)
- [ ] Import ORM via Odoo Shell (`migration/import_all.py` + scripts shell)
- [ ] Contrôles post-import : intégrité référentielle, compteurs, incohérences
- [ ] Rapport de migration avec statistiques réelles

## Phase 6 — IA : validation réelle
- [ ] Provider configuré via variable d'environnement (clé hors code)
- [ ] 3 supports PDF réels (ERP, BDD, Génie logiciel) créés pour démo
- [ ] Générations réelles exécutées, résumés persistés, publiés, consultés étudiant
- [ ] Grille d'évaluation sur 5 (fidélité, couverture, clarté, concision, hallucinations, pédagogie, temps)
- [ ] Tests d'échec fournisseur (clé invalide simulée en test uniquement, timeout)

## Phase 7 — Tests et recette
- [ ] Tests unitaires Odoo (`odoo-bin -i ... --test-enable -d ensiasd_erp_test`)
- [ ] Matrice de tests (ID, exigence, préconditions, étapes, attendu, obtenu, statut, preuve)
- [ ] Tests sécurité croisés avec comptes démo (admin/prof/étu1/étu2)
- [ ] Non-régression après corrections

## Phase 8 — Vérification visuelle
- [ ] Parcours réel navigateur (Playwright) avec les 4 comptes
- [ ] Captures réelles → docs/screenshots/ (noms explicites)
- [ ] Correction anomalies visuelles détectées

## Phase 9 — Documentation et rapport
- [ ] README, guides (installation, lancement, utilisateur), scénario démo, Q&A soutenance
- [ ] Plan déploiement + plan formation + gestion résistances
- [ ] Rapport académique PDF ≤ 25 pages (ReportLab), source modifiable conservé
- [ ] Contrôle visuel des 25 pages (marges, titres, tableaux, pagination, débordements)

## Phase 10 — Audit final
- [ ] Audit indépendant global (FINAL_AUDIT.md), corrections + re-tests
- [ ] Definition of Done vérifiée ligne par ligne
- [ ] Synthèse finale avec états VALIDÉE/ÉCHOUÉE/NON VÉRIFIÉE/BLOQUÉE par exigence

## Definition of Done (conditions de terminaison)
- [ ] PDF analysé + matrice complète (REQ-01..REQ-26)
- [ ] Bases indépendantes créées, anciennes bases intactes, install Odoo préservée
- [ ] Instance dédiée fonctionne sur 8070
- [ ] 7 Excel bruts existent, minima respectés après migration, anomalies documentées
- [ ] Nettoyage + migration réellement exécutés et vérifiés
- [ ] ≥ 3 modules standard réellement utilisés
- [ ] Module custom installé ; admin/prof/étudiant fonctionnels ; permissions réellement appliquées
- [ ] Règles de gestion testées ; supports déposés ; IA générée réellement ; résumés enregistrés/consultables ; qualité évaluée
- [ ] Interfaces vérifiées navigateur ; tests critiques réussis ; anomalies majeures résolues
- [ ] Captures réelles ; code organisé ; lancement reproductible ; déploiement + formation documentés
- [ ] Rapport PDF final ≤ 25 pages ; noms exacts ; scénario démo ; audit final ; aucun résultat fictif présenté comme réel
- [ ] Validations humaines restantes clairement identifiées
