# PROGRESS.md — Suivi de l'avancement réel

Dernière mise à jour : 2026-12-13 (fin de projet)

| Phase | État | Preuves |
|-------|------|---------|
| 0. Cadrage + audit | ✅ Terminé | REQUIREMENTS.md, AGENTS.md, docs/architecture/cadrage.md |
| 1. 7 Excel bruits | ✅ Terminé | data/raw/ (7 fichiers, 39 anomalies), manifeste_anomalies.json |
| 2. Conception | ✅ Terminé | docs/architecture/conception.md + module installé |
| 3. Infra Odoo isolée | ✅ Terminé | config/odoo_ensiasd.conf, bases ensiasd_erp(_test), logs/init_* |
| 4. Module ensiasd_school | ✅ Installé | logs/install_module7.log, 14 modèles, 34 ir.access, menus 3 profils |
| 5. IA réelle | ✅ Validée | 3 générations réelles (101–146 s), résumés publiés, logs/generation_ia2.log |
| 6. Migration | ✅ Terminé | cleaning_report.json (16 rejets, 6 corrections), import_report.json (40/10/12/2, 706 notes) |
| 7. Tests | ✅ Terminé | 31 tests, 0 échec, 0 erreur — logs/tests_run11.log |
| 8. Vérification visuelle | ✅ Terminé | 19 captures réelles docs/screenshots/ (3 profils + sécurité) |
| 9. Docs + rapport | ✅ Terminé | README + 4 guides + cadrage/conception + Rapport_Final_ERP_ENSIASD.pdf (12 p) |
| 10. Audit final | ✅ Terminé | FINAL_AUDIT.md |

## Journal des actions réelles
- 2026-12-13 : PDF lu intégralement ; 26 exigences extraites ; audit lecture seule de l'installation.
- 2026-12-13 : 7 fichiers Excel bruits générés (41 étu, 11 profs, 13 mod, 15 EDT, 13 ctrl, 13 ex, 480 notes) ; 39 anomalies documentées.
- 2026-12-13 : Bases `ensiasd_erp`/`ensiasd_erp_test` créées en 2 étapes (contourne le conflit res.lang Odoo 20). Anciennes bases TP_zakaria/ensiasdt1 intactes ; service 8069 intact.
- 2026-12-13 : Modules standard contacts/calendar/hr installés ; module `ensiasd_school` développé puis installé après adaptations Odoo 20 (models.Constraint, res.groups.privilege, ir.access avec domaines, RNG vues search, champs calendrier stockés, display_name).
- 2026-12-13 : Nettoyage exécuté (6 corrections, 16 rejets motivés, règle GI-II→SDIA2 par évidence du groupe) ; import ORM idempotent (40 étu/10 profs/12 mod/2 fil/12 séances/11 ctrl/11 ex/473 notes + 233 finales calculées) ; 50 contacts + 10 employés + 22 événements calendrier créés.
- 2026-12-13 : RG-10 validée en conditions réelles (conflit bloqué par le serveur puis rejeté au nettoyage).
- 2026-12-13 : 4 comptes de démo créés et liés ; instance dédiée démarrée sur 8070 ; isolation vérifiée (dbfilter).
- 2026-12-13 : Fournisseur IA réel testé (4 modèles comparés) ; mistral-large retenu ; 3 résumés générés, vérifiés, publiés ; grille d'évaluation 4,6/5.
- 2026-12-13 : Recette visuelle navigateur (3 profils) : 19 captures ; 4 anomalies détectées et corrigées (calendrier store, libellés display_name, badge kanban, action résumés étudiant) puis re-validées.
- 2026-12-13 : 31 tests automatisés verts ; documentation complète (README, installation, lancement, utilisateur, démo+Q&A, déploiement/formation, cadrage, conception) ; rapport final PDF 12 pages généré et contrôlé visuellement.

## Anomalies rencontrées et résolues (extraits)
1. `res.lang url_code` en double à la création combinée base+langue → procédure en 2 étapes.
2. `_sql_constraints` supprimé en Odoo 20 → `models.Constraint`.
3. `ir.model.access`/`ir.rule` remplacés par `ir.access` (opérations crud/r/ru/cru + domaines).
4. `res.groups.category_id` → `res.groups.privilege` + `privilege_id`.
5. `res.users.groups_id` → `group_ids` ; `ir.config_parameter.get_param` → `get_str/get_float/set_str/set_float`.
6. Vue calendrier : champs datetime calculés doivent être `store=True`.
7. RNG vues search Odoo 20 : pas de wrapper `<group>` autour des group_by ; `name` obligatoire sur les filtres terminaux.
8. Binary Odoo 20 : `BinaryBytes` sans `len()` ; base64 `bytes` refusé à la création (décoder en str).
9. Action résumés étudiant : `view_id` persistant après suppression du XML → réinitialisation explicite `view_id=False`.
