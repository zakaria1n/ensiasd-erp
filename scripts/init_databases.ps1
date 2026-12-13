# Initialisation des bases du projet (isolées) : ensiasd_erp + ensiasd_erp_test
# Crée UNIQUEMENT ces deux bases ; ne touche à aucune base existante.
# Procédure en deux étapes (contourne le conflit res.lang url_code si --load-language
# est passé en même temps que la création d'une base neuve sur Odoo 20 Windows) :
#   étape 1 : création de la base (module base, langue en_US)
#   étape 2 : installation de la langue française sur la base existante
# Usage: .\scripts\init_databases.ps1 [-Modules "contacts,calendar,hr,ensiasd_school"] [-Update ensiasd_school]
param(
    [string]$Modules = "",
    [string]$Update = ""
)
$ErrorActionPreference = "Stop"
# Le mot de passe PostgreSQL est lu dans .env (jamais codé en dur)
$DbPasswordLine = Get-Content "$Root\.env" | Where-Object { $_ -match '^ENSIASD_DB_PASSWORD=' } | Select-Object -First 1
if (-not $DbPasswordLine) { throw "ENSIASD_DB_PASSWORD manquant dans .env" }
$env:PGPASSWORD = ($DbPasswordLine -split '=', 2)[1]
$Root = Split-Path -Parent $PSScriptRoot

& python -I "$Root\scripts\setup_config.py"

$OdooPython = "C:\Program Files\Odoo 20.0.20261005\python\python.exe"
$OdooBin = "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin"
$Conf = "$Root\config\odoo_ensiasd.conf"
$LogDir = "$Root\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$installArgs = @()
if ($Modules) { $installArgs = @("-i", $Modules) }
if ($Update) { $installArgs += @("-u", $Update) }

foreach ($db in @("ensiasd_erp", "ensiasd_erp_test")) {
    $exists = & "C:\Program Files\Odoo 20.0.20261005\PostgreSQL\bin\psql.exe" -h localhost -p 5432 -U odoo -w -t -A `
        -c "SELECT 1 FROM pg_database WHERE datname='$db';" 2>$null
    if (-not $exists) {
        Write-Host "=== [$db] étape 1 : création de la base ==="
        & $OdooPython $OdooBin -c $Conf -d $db --stop-after-init 2>&1 | Tee-Object -FilePath "$LogDir\init_${db}_step1.log" -Append
        if ($LASTEXITCODE -ne 0) { throw "Échec création $db (voir $LogDir\init_${db}_step1.log)" }
        Write-Host "=== [$db] étape 2 : installation du français ==="
        & $OdooPython $OdooBin -c $Conf -d $db --load-language fr --stop-after-init 2>&1 | Tee-Object -FilePath "$LogDir\init_${db}_step2.log" -Append
        if ($LASTEXITCODE -ne 0) { throw "Échec langue FR sur $db (voir $LogDir\init_${db}_step2.log)" }
    }
    if ($installArgs.Count -gt 0) {
        Write-Host "=== [$db] installation/mise à jour modules : $Modules $Update ==="
        & $OdooPython $OdooBin -c $Conf -d $db --load-language fr --stop-after-init @installArgs 2>&1 |
            Tee-Object -FilePath "$LogDir\init_${db}_modules.log" -Append
        if ($LASTEXITCODE -ne 0) { throw "Échec modules sur $db (voir $LogDir\init_${db}_modules.log)" }
    }
}
Write-Host "Bases du projet prêtes."
