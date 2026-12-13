# ENSIASD-ERP — Système de gestion scolaire de l'ENSIASD Taroudant

Projet de fin de module ERP : remplacement des fichiers Excel de scolarité par un ERP
Odoo 20 centralisé, avec service de résumés de cours par intelligence artificielle.

**Équipe** : BELLAOUI BRAHIM · DAHKOUNE ZAKARIA · SANBOULI MOUNIR — Année universitaire 2026-2027

## Démarrage rapide

```powershell
# 1. Instance dédiée (port 8070, base ensiasd_erp) — ne touche pas aux autres projets
.\scripts\start_instance.ps1

# 2. Ouvrir http://localhost:8070 (base ensiasd_erp)

# 3. Comptes de démonstration (environnement académique local)
#    Administration : admin.ensiasd  / Admin2026!
#    Professeur P001: a.elmansouri   / Prof2026!
#    Étudiant GI2   : e2026001       / Etu2026!
#    Étudiant SDIA2 : e2026023       / Etu2026!
```

## Ce que contient le système

- **Gestion scolaire complète** : filières, modules, étudiants, professeurs, séances
  (emplois du temps), contrôles, examens, surveillances, notes (contrôle/examen/note finale
  40 % + 60 % configurable).
- **3 espaces distincts** : Administration (gestion complète + tableau de bord),
  Professeur (ses modules, saisie des notes, supports, résumés IA), Étudiant
  (emploi du temps de sa filière, ses notes, contenus publiés).
- **Sécurité** : 3 groupes Odoo + ACL (`ir.access`) + règles par enregistrement
  (un étudiant ne voit que ses notes, un professeur que ses modules, les étudiants
  ne voient que les supports/résumés publiés de leur filière).
- **Intégration IA réelle** : dépôt d'un support PDF → extraction du texte
  (pdfminer.six) → segmentation → appel du modèle LLM (API compatible OpenAI)
  → résumé structuré enregistré → vérification → publication → consultation étudiante.
- **Modules standard utilisés et justifiés** : Contacts (fiches partenaires des
  étudiants/professeurs), Calendrier (événements d'agenda des contrôles/examens
  pour les professeurs concernés), Employés/HR (fiches employés des professeurs).

## Structure du dépôt

| Dossier | Contenu |
|---|---|
| `addons/ensiasd_school/` | Module personnalisé Odoo 20 (modèles, vues, sécurité, tests, service IA) |
| `config/` | Configuration Odoo dédiée (exemple + générée, mots de passe hors Git) |
| `data/raw/` | Les 7 fichiers Excel « système existant » (bruits, congelés) |
| `data/cleaned/`, `data/rejected/`, `data/reports/` | Sorties du pipeline de migration |
| `migration/` | Scripts de profilage, nettoyage et import ORM |
| `scripts/` | Génération des données, comptes de démo, génération IA, lancement |
| `docs/` | Architecture, captures d'écran réelles, évaluation IA, guides, rapport |
| `AGENTS.md` | Contraintes durables d'exécution du projet |

## Documentation

- [Guide d'installation](docs/guides/installation.md)
- [Guide de lancement](docs/guides/lancement.md)
- [Guide utilisateur](docs/guides/utilisateur.md)
- [Scénario de démonstration + Q&A soutenance](docs/guides/demo_soutenance.md)
- [Plan de déploiement et formation](docs/guides/deploiement_formation.md)
- [Rapport final](docs/rapport/Rapport_Final_ERP_ENSIASD.pdf)

## Secrets et configuration

Aucune clé API n'est versionnée. Copier `.env.example` vers `.env` et renseigner
`ENSIASD_AI_API_KEY`. `.env`, `config/odoo_ensiasd.conf` (généré) et les sauvegardes
sont exclus de Git via `.gitignore`.

## Isolation

Ce projet tourne sur une **instance dédiée** (port 8070, `dbfilter ^ensiasd_erp.*`,
filestore séparé). Il ne touche ni au service Windows `odoo-server-20.0` existant
(port 8069), ni aux bases `TP_zakaria` et `ensiasdt1`.
