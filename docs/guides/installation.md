# Guide d'installation — ENSIASD-ERP

## Prérequis
- Odoo 20 installé nativement sous Windows : `C:\Program Files\Odoo 20.0.20261005`
  (installation existante, ne pas réinstaller)
- PostgreSQL 16 du bundle Odoo (service `PostgreSQL_For_Odoo` en cours d'exécution)
- Python système 3.11+ avec `openpyxl` et `pandas` (pour la phase données/migration)
- Le dossier du projet, par exemple `D:\Dev\ERP_PROJET`

## 1. Configuration de l'instance dédiée

La configuration concrète est générée depuis le modèle + `.env` (mots de passe hors Git) :

```powershell
python -I scripts\setup_config.py
```

Fichiers concernés :
- `config\odoo_ensiasd.conf.example` — modèle versionné (sans secret)
- `.env` — `ENSIASD_DB_PASSWORD`, `ENSIASD_DB_ADMIN_PASSWD`, clés IA (à créer, ne pas versionner)
- `config\odoo_ensiasd.conf` — généré, port 8070/8071, `dbfilter = ^ensiasd_erp.*`,
  filestore `data\odoo_data` (tous deux ignorés par Git)

## 2. Création des bases du projet

```powershell
.\scripts\init_databases.ps1 -Modules "contacts,calendar,hr,ensiasd_school"
```

Le script :
1. crée `ensiasd_erp` et `ensiasd_erp_test` si absentes (création en 2 étapes :
   base puis `--load-language fr`, pour contourner le conflit `res.lang.url_code`
   d'Odoo 20 lors d'une création combinée) ;
2. installe les modules standard et le module `ensiasd_school` sur les deux bases.

> ⚠️ Ne JAMAIS exécuter de suppression/écrasement sur les bases existantes
> `TP_zakaria` et `ensiasdt1` (autres projets).

## 3. Données de démonstration (optionnel — bases déjà livrées avec les données)

Les bases livrées contiennent déjà les données migrées. Pour reconstruire
l'environnement à l'identique depuis zéro :

```powershell
# 7 fichiers Excel bruits (data/raw/)
python -I scripts\generate_excel_data.py

# profilage + nettoyage (data/cleaned, rejected, reports)
python -I migration\clean_and_profile.py

# import ORM dans ensiasd_erp (via Odoo Shell)
"..\..\Program Files\Odoo 20.0.20261005\python\python.exe" "..\..\Program Files\Odoo 20.0.20261005\server\odoo-bin" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < migration\import_ensiasd.py

# comptes de démonstration
"..\..\Program Files\Odoo 20.0.20261005\python\python.exe" "..\..\Program Files\Odoo 20.0.20261005\server\odoo-bin" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < scripts\setup_demo_users.py
```

## 4. Clé API de l'intégration IA (nécessaire pour la génération réelle)

1. Copier `.env.example` vers `.env`.
2. Renseigner :
   - `ENSIASD_AI_API_BASE` : endpoint compatible OpenAI
   - `ENSIASD_AI_API_KEY` : la clé (jamais dans le code, Git, captures ou rapport)
   - `ENSIASD_AI_MODEL` : modèle à utiliser (ex. `mistralai/mistral-large-4-1t-a52b`)
3. Redémarrer l'instance (`scripts\start_instance.ps1`) pour que les variables
   soient prises en compte.

Sans clé, toute l'intégration fonctionne et affiche une erreur contrôlée claire ;
seule la génération réelle est impossible.

## 5. Tests automatisés (base de test isolée)

```bash
"C:\Program Files\Odoo 20.0.20261005\python\python.exe" ^
  "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin" ^
  -c config\odoo_ensiasd.conf --http-port=8099 ^
  -d ensiasd_erp_test -u ensiasd_school --test-enable --stop-after-init ^
  --test-tags /ensiasd_school
```

Résultat attendu : `0 failed, 0 error(s) of 31 tests`.

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| Port 8070 occupé | instance déjà lancée | `netstat -ano | findstr :8070` puis `taskkill /F /PID <pid>` et relancer |
| « Invalid language code: fr_FR » | fr non activé | base créée avec `--load-language fr` (2 étapes), ou activer via `res.lang` |
| Erreur « Field has no SQL representation » sur le calendrier | champ calculé non stocké | utiliser des champs `store=True` pour les dates de vue calendrier |
| 404 du fournisseur IA | modèle inconnu de l'endpoint | vérifier `ENSIASD_AI_MODEL` avec l'endpoint configuré (liste `/v1/models`) |
