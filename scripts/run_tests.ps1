# Exécute la suite de tests automatisés du module ensiasd_school sur une base de test RECRÉÉE.
# La base ensiasd_erp_test est une base du projet (jamais les bases des autres projets).
# Usage : .\scripts\run_tests.ps1 [-KeepLog]
$ErrorActionPreference = "Continue"  # odoo-bin écrit son journal sur stderr : Stop transformerait chaque ligne en exception
$Root = Split-Path -Parent $PSScriptRoot

python -X utf8 "$Root\scripts\setup_config.py"
if ($LASTEXITCODE -ne 0) { throw "Configuration impossible : complétez .env." }

$envLines = Get-Content "$Root\.env"
function Get-EnvVar($name, $default) {
    $l = $envLines | Where-Object { $_ -match "^$name=" } | Select-Object -First 1
    if ($l) { return ($l -split '=', 2)[1] }
    return $default
}
$OdoRoot = Get-EnvVar "ENSIASD_ODOO_ROOT" "C:/Program Files/Odoo 20.0.20261005"
$env:PGPASSWORD = Get-EnvVar "ENSIASD_DB_PASSWORD" ""
if (-not $env:PGPASSWORD) { throw "ENSIASD_DB_PASSWORD manquant dans .env" }

$Py = "$OdoRoot/python/python.exe"
$Bin = "$OdoRoot/server/odoo-bin"
$Conf = "$Root\config\odoo_ensiasd_test.conf"
$Psql = "$OdoRoot/PostgreSQL/bin/psql.exe"
$DropDb = "$OdoRoot/PostgreSQL/bin/dropdb.exe"
$Db = "ensiasd_erp_test"
New-Item -ItemType Directory -Force -Path "$Root\logs" | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = "$Root\logs\tests_$Stamp.log"

# 1. Base de test recréée de zéro (évite les résidus de fichiers .__gc du ramasse-miettes Windows)
$exists = & $Psql -h localhost -p 5432 -U odoo -d postgres -t -A -c "SELECT 1 FROM pg_database WHERE datname='$Db';" 2>$null
if ($exists -match "1") { & $DropDb -h localhost -p 5432 -U odoo -f $Db }
$filestore = "$Root\data\odoo_data\filestore\ensiasd_erp_test"
if (Test-Path $filestore) { Remove-Item -Recurse -Force $filestore }
& $Py $Bin -c $Conf -d $Db --stop-after-init 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Échec de création de la base de test" }
# Activation du français (Odoo 20 : --load-language est ignoré sur cette build, on passe par l'assistant)
$frScript = @'
fr = env["res.lang"].with_context(active_test=False).search([("code", "=", "fr_FR")], limit=1)
if fr and not fr.active:
    env["base.language.install"].create({"lang_ids": [(6, 0, fr.ids)]}).lang_install()
    env.cr.commit()
    print("FR_ACTIVATED")
else:
    print("FR_ALREADY_ACTIVE")
'@
$frScript | & $Py $Bin shell -c $Conf -d $Db --no-http 2>&1 | Select-String "FR_ACTIVATED|FR_ALREADY_ACTIVE" | Out-Null

# 2. Installation du module + exécution des tests
& $Py $Bin -c $Conf -d $Db -i ensiasd_school --test-enable --stop-after-init --test-tags /ensiasd_school 2>&1 |
    Tee-Object -FilePath $LogFile | Out-Null

# 3. Synthèse
$synthese = Select-String -Path $LogFile -Pattern "(\d+) failed, (\d+) error\(s\) of (\d+) tests" | Select-Object -Last 1
if (-not $synthese) { throw "Résultat de tests introuvable — voir $LogFile" }
Write-Host ("RESULTAT : {0} test(s) — {1} échec(s), {2} erreur(s)" -f $synthese.Matches[0].Groups[3].Value, $synthese.Matches[0].Groups[1].Value, $synthese.Matches[0].Groups[2].Value)
Select-String -Path $LogFile -Pattern "^(ERROR|FAIL): |ERROR: Test|FAIL: Test" | ForEach-Object { Write-Host $_.Line }
Write-Host "Journal complet : $LogFile"
if ($synthese.Matches[0].Groups[1].Value -ne "0" -or $synthese.Matches[0].Groups[2].Value -ne "0") { exit 1 }
exit 0
