# Guide de lancement — ENSIASD-ERP

## Lancer l'instance

```powershell
.\scripts\start_instance.ps1
```

- URL : **http://localhost:8070** (base `ensiasd_erp`)
- L'ancien service Odoo (port 8069) continue de fonctionner normalement.
- Journal : `logs\odoo_ensiasd.log`

## Arrêter l'instance

Fermer la fenêtre PowerShell, ou :

```powershell
netstat -ano | findstr :8070     # récupérer le PID à la dernière colonne
taskkill /F /PID <PID>
```

## Comptes de démonstration

| Profil | Identifiant | Mot de passe | Voir quoi |
|---|---|---|---|
| Administration scolarité | `admin.ensiasd` | `Admin2026!` | Menus « Administration » : tableau de bord, étudiants, professeurs, filières, modules, emplois du temps, contrôles, examens, surveillances, notes, supports, résumés IA, configuration |
| Professeur (P001, GI-101 + GI-103) | `a.elmansouri` | `Prof2026!` | Menu « Espace Professeur » : ses séances uniquement, saisie des notes de ses modules, ses supports, génération/publication de résumés IA |
| Étudiant 1 (GI2) | `e2026001` | `Etu2026!` | Menu « Espace Étudiant » : EDT de sa filière, ses 18 notes, contrôles/examens, supports et résumés publiés de GI2 |
| Étudiant 2 (SDIA2) | `e2026023` | `Etu2026!` | Idem, filière SDIA2 (vérifier qu'il ne voit PAS les contenus GI2) |

Mot de passe de l'administrateur technique Odoo interne : `admin` / `admin` (à changer
avant toute mise en production réelle).

## Vérifier l'isolation

- La page de connexion ne propose que la base `ensiasd_erp` (dbfilter).
- Aucun menu des anciens projets n'apparaît.
- Les bases `TP_zakaria` et `ensiasdt1` restent intactes et servies par le service
  d'origine sur le port 8069.
