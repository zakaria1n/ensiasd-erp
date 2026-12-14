# Lance l'instance Odoo DÉDIÉE au projet (http://localhost:8070 — base ensiasd_erp uniquement).
# Ne touche ni au service Windows odoo-server-20.0 (port 8069), ni aux bases des autres projets.
# La configuration est régénérée depuis le modèle + .env (secrets jamais codés en dur).
$ErrorActionPreference = "Continue"  # odoo-bin journalise sur stderr : Stop casserait le démarrage
$Root = Split-Path -Parent $PSScriptRoot

python -X utf8 "$Root\scripts\setup_config.py"
if ($LASTEXITCODE -ne 0) { throw "Configuration impossible : complétez .env (voir .env.example)." }

$envLines = Get-Content "$Root\.env"
$OdoRootEnv = ($envLines | Where-Object { $_ -match '^ENSIASD_ODOO_ROOT=' }) -split '=', 2
$OdoRoot = if ($OdoRootEnv) { $OdoRootEnv[1] } else { "C:/Program Files/Odoo 20.0.20261005" }
# Les variables du fournisseur IA sont injectées dans l'environnement du processus Odoo (clé hors code)
foreach ($line in $envLines) {
    if ($line -match '^(ENSIASD_AI_[A-Z_]+)=(.*)$') { Set-Item -Path "env:$($Matches[1])" -Value $Matches[2] }
}

$OdooPython = "$OdoRoot/python/python.exe"
$OdooBin = "$OdoRoot/server/odoo-bin"
$Conf = "$Root\config\odoo_ensiasd.conf"
New-Item -ItemType Directory -Force -Path "$Root\logs" | Out-Null

# Arrêt d'une éventuelle instance précédente sur le port 8070 (instance du projet uniquement)
$conn = Get-NetTCPConnection -LocalPort 8070 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($conn) { Stop-Process -Id $conn.OwningProcess -Force; Start-Sleep -Seconds 2 }

Write-Host "Instance ENSIASD-ERP : http://localhost:8070  (base ensiasd_erp) — Ctrl+C pour arrêter"
& $OdooPython $OdooBin -c $Conf 2>&1 | Tee-Object -FilePath "$Root\logs\odoo_ensiasd.log" -Append
