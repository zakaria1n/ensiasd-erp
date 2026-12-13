# Exécute la génération IA réelle : charge .env puis Odoo Shell (via bash pour la redirection d'entrée).
# La clé API reste dans .env (gitignorée) et n'apparaît jamais dans les logs ou le code.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
bash -c "set -a; source '$Root/.env'; set +a; '/c/Program Files/Odoo 20.0.20261005/python/python.exe' '/c/Program Files/Odoo 20.0.20261005/server/odoo-bin' shell -c '$Root/config/odoo_ensiasd.conf' -d ensiasd_erp < '$Root/scripts/run_real_ai_generation.py'" 2>&1 |
    Tee-Object -FilePath "$Root\logs\generation_ia.log" -Append
