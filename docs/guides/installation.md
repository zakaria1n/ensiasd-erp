# Guide d'installation — ENSIASD-ERP (V2)

## Prérequis
- Odoo 20 installé nativement sous Windows : `C:\Program Files\Odoo 20.0.20261005`
  (installation existante, ne pas réinstaller)
- PostgreSQL 16 du bundle Odoo (service `PostgreSQL_For_Odoo` en cours d'exécution)
- Python système 3.11+ avec `openpyxl` et `pandas` (pour la migration V2)
- Dossier du projet : `D:\Dev\ERP_PROJET`

## 1. Configuration de l'instance dédiée

La configuration concrète est générée depuis le modèle + `.env` (mots de passe hors Git) :

```powershell
python -I scripts\setup_config.py
```

Fichiers concernés :
- `config\odoo_ensiasd.conf.example` — modèle versionné (sans secret)
- `.env` — `ENSIASD_DB_PASSWORD`, `ENSIASD_DB_ADMIN_PASSWD`, clés IA, mots de passe démo (à créer depuis `.env.example`, ne pas versionner)
- `config\odoo_ensiasd.conf` et `config\odoo_ensiasd_test.conf` — générés (ports 8070/8071 et 8099/8072, `dbfilter = ^ensiasd_erp$` et `^ensiasd_erp_test$`, filestore `data\odoo_data`, ignorés par Git)

## 2. Création des bases du projet

```powershell
.\scripts\init_databases.ps1 -Modules "contacts,calendar,hr,portal,ensiasd_school"
```

Le script :
1. crée `ensiasd_erp` et `ensiasd_erp_test` si absentes (création en 2 étapes : base puis `--load-language fr`, pour contourner le conflit `res.lang.url_code` d'Odoo 20) ;
2. installe les modules standard (`contacts`, `calendar`, `hr`, `portal`) et le module `ensiasd_school` sur les deux bases.

> ⚠️ Ne JAMAIS exécuter de suppression/écrasement sur les bases existantes `TP_zakaria` et `ensiasdt1` (autres projets, port 8069).

## 3. Données de démonstration V2 (bases déjà livrées avec les données)

Les bases livrées contiennent déjà les données migrées (filières `MGSI` et `SDBDIA`, 40 étudiants, 10 professeurs, 12 modules, 12 séances, 11 contrôles, 11 examens, 438 notes importées + 197 notes finales = 635 notes, 3 supports + 3 résumés IA publiés). Pour reconstruire à l'identique depuis zéro :

```powershell
# 1) 7 fichiers Excel V2 bruités (39 anomalies injectées) -> data/v2/
python -X utf8 scripts\generate_excel_data_v2.py

# 2) Profilage + nettoyage V2 -> data/cleaned_v2/, data/rejected_v2/, data/reports/
python -X utf8 migration\clean_and_profile_v2.py

# 3) Import ORM idempotent dans ensiasd_erp (via cmd < pour éviter le BOM PowerShell)
cmd /c "\"C:\Program Files\Odoo 20.0.20261005\python\python.exe\" \"C:\Program Files\Odoo 20.0.20261005\server\odoo-bin\" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < migration\import_ensiasd_v2.py"

# 4) Comptes de démonstration (.uiz.ac.ma, mots de passe depuis .env)
cmd /c "\"C:\Program Files\Odoo 20.0.20261005\python\python.exe\" \"C:\Program Files\Odoo 20.0.20261005\server\odoo-bin\" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < scripts\setup_demo_users.py"
```

## 4. Clé API de l'intégration IA (Google Gemini via API compatible OpenAI)

1. Copier `.env.example` vers `.env`.
2. Renseigner :
   - `ENSIASD_AI_PROVIDER=openai_compatible`
   - `ENSIASD_AI_API_BASE=https://generativelanguage.googleapis.com/v1beta/openai`
   - `ENSIASD_AI_API_KEY` : votre clé Google AI Studio (jamais dans le code, Git, captures ou rapport)
   - `ENSIASD_AI_MODEL=gemini-3.5-flash-lite`
3. Redémarrer l'instance (`.\scripts\start_instance.ps1`) pour charger les variables d'environnement.

Sans clé, toute l'application fonctionne et les échecs IA sont journalisés proprement dans l'état `Erreur`.

## 5. Tests automatisés et contrôle des secrets

```powershell
.\scripts\run_tests.ps1
python -X utf8 scripts\check_secrets.py
```

`run_tests.ps1` cible exclusivement la base isolée `ensiasd_erp_test` (port 8099). Résultat attendu : `0 failed, 0 error(s)` sur les **38 tests** de `ensiasd_school`.

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| Port 8070 occupé | instance déjà lancée | `netstat -ano | findstr :8070` puis `taskkill /F /PID <pid>` et relancer |
| `SyntaxError` dans `odoo-bin shell` | Pipe PowerShell ajoutant un BOM UTF-8 | Utiliser `cmd /c "... < script.py"` |
| `Field has no SQL representation` | champ calculé non stocké | Utiliser `store=True` pour les dates de vue calendrier |
| Erreur 404 du fournisseur IA | modèle retiré ou indisponible | Vérifier `ENSIASD_AI_MODEL` (ex. `gemini-3.5-flash-lite`) |
