# Lancement de l'instance Odoo dédiée au projet ENSIASD-ERP (port 8070)
# Ne touche ni au service odoo-server-20.0 (port 8069) ni aux bases existantes.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

# Génère/maintient la config concrète depuis le modèle + .env
& "$Root\scripts\setup_config.py" 2>$null
if (-not $?) { & (Get-Command python).Source -I "$Root\scripts\setup_config.py" }

$OdooPython = "C:\Program Files\Odoo 20.0.20261005\python\python.exe"
$OdooBin = "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin"
$Conf = "$Root\config\odoo_ensiasd.conf"
$LogDir = "$Root\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

Write-Host "Démarrage de l'instance ENSIASD (http://localhost:8070) ..."
& $OdooPython $OdooBin -c $Conf --database ensiasd_erp --load-language fr --logdir $LogDir 2>&1 | Tee-Object -FilePath "$LogDir\odoo_ensiasd.log" -Append
