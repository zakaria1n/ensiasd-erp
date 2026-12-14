# Guide de lancement — ENSIASD-ERP (V2)

## Lancer l'instance dédiée

```powershell
.\scripts\start_instance.ps1
```

- URL : **http://localhost:8070** (base `ensiasd_erp`, filière `dbfilter = ^ensiasd_erp.*$`)
- Le service Odoo historique (port 8069) et les bases `TP_zakaria` / `ensiasdt1` restent intacts.
- Journal d'exécution : `logs\odoo_ensiasd.log`

## Arrêter l'instance

Fermer la fenêtre PowerShell ou exécuter :

```powershell
netstat -ano | findstr :8070
taskkill /F /PID <PID>
```

## Comptes de démonstration V2

Les mots de passe ci-dessous correspondent aux valeurs par défaut configurées via `.env` / `scripts/setup_demo_users.py` (réservés à la démonstration locale) :

| Profil | Identifiant | Mot de passe | Périmètre vérifié |
|---|---|---|---|
| Administration scolarité | `admin.ensiasd` | `Admin2026!` | Back-office complet : Dashboard OWL, Filières (`MGSI`, `SDBDIA`), Modules (12), Étudiants (40), Professeurs (10), Emplois du temps (12 séances), Contrôles (11), Examens (11), Surveillances (42), Notes (635), Supports/Résumés IA, Configuration |
| Professeur (P001, `MGS-101` + `MGS-103`) | `a.elmansouri@ensiasd.uiz.ac.ma` | `Prof2026!` | « Espace Professeur » : dashboard « Ma journée », ses 2 séances, 122 notes sur ses 2 modules, dépôt PDF, génération IA asynchrone (`gemini-3.5-flash-lite`), relecture humaine (`Marquer vérifié`) et publication |
| Professeur (P006, `SDB-203`) | `n.lahlou@ensiasd.uiz.ac.ma` | `Prof2026!` | Espace Professeur filtré sur `SDB-203` (filière `SDBDIA`) |
| Étudiant 1 (Portail `/my`, `MGSI`) | `mohamed.alaoui@etu.ensiasd.uiz.ac.ma` | `Etu2026!` | Portail natif Odoo (`/my`) : `/my/emploi-du-temps`, `/my/notes`, `/my/supports`, `/my/resume/<id>` — uniquement ses notes et contenus `MGSI` publiés |
| Étudiant 2 (Portail `/my`, `SDBDIA`) | `aya.sabri@etu.ensiasd.uiz.ac.ma` | `Etu2026!` | Portail natif Odoo (`/my`) — filière `SDBDIA` uniquement (isolation RG-14 vérifiée : aucun accès aux contenus `MGSI`) |

## Vérifier l'isolation

- La page de connexion ne sert que `ensiasd_erp` (`list_db = False` côté config de prod recommandée, `dbfilter = ^ensiasd_erp.*$` localement).
- Les étudiants ne passent pas par le backend Odoo : ils accèdent exclusivement au portail web `/my`.
- Aucune donnée ou menu des bases `TP_zakaria` et `ensiasdt1` n'apparaît.
