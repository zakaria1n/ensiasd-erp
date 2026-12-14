#!/usr/bin/env bash
# Petites commandes de développement du projet (Git Bash) — cible UNIQUEMENT les bases du projet.
#   dev.sh shell <db> < script.py    : Odoo Shell sur ensiasd_erp ou ensiasd_erp_test
#   dev.sh update <db>               : met à jour (-u) le module ensiasd_school
#   dev.sh tests                     : recrée la base de test et exécute la suite de tests
#   dev.sh start | stop | status     : instance dédiée port 8070
#   dev.sh pg "<SQL>"                : requête en lecture sur ensiasd_erp (psql)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
load_env() { set -a; . "$ROOT/.env"; set +a; }
load_env
ODOO_ROOT="${ENSIASD_ODOO_ROOT:-C:/Program Files/Odoo 20.0.20261005}"
PY="$ODOO_ROOT/python/python.exe"; BIN="$ODOO_ROOT/server/odoo-bin"
CONF="$ROOT/config/odoo_ensiasd.conf"; TCONF="$ROOT/config/odoo_ensiasd_test.conf"
DB="${2:-ensiasd_erp}"
case "$1" in
  shell)  "$PY" "$BIN" shell -c "$CONF" -d "$DB" ;;
  update) MSYS_NO_PATHCONV=1 "$PY" "$BIN" -c "$CONF" --http-port=8099 -d "$DB" -u ensiasd_school --stop-after-init ;;
  tests)  MSYS_NO_PATHCONV=1 "$PY" "$BIN" -c "$TCONF" -d ensiasd_erp_test -u ensiasd_school --test-enable --stop-after-init --test-tags /ensiasd_school 2>&1 | tee "logs/tests_last.log" | grep -E "failed, |ERROR: Test|FAIL: Test" ;;
  start)  mkdir -p logs; ( set -a; . "$ROOT/.env"; set +a; nohup "$PY" "$BIN" -c "$CONF" >> logs/odoo_ensiasd.log 2>&1 & ) ; sleep 14; curl -s -o /dev/null -w "instance http://localhost:8070 -> %{http_code}\n" http://localhost:8070/web/login ;;
  stop)   PID=$(netstat -ano | grep ":8070" | grep LISTENING | awk '{print $5}' | head -1 || true); if [ -n "${PID:-}" ]; then taskkill //F //PID "$PID" >/dev/null && echo "instance arrêtée (PID $PID)"; else echo "aucune instance sur 8070"; fi ;;
  status) netstat -ano | grep ":8070" | grep LISTENING | head -1 || echo "instance non démarrée" ;;
  pg)     PGPASSWORD="$ENSIASD_DB_PASSWORD" PGCLIENTENCODING=UTF8 "$ODOO_ROOT/PostgreSQL/bin/psql.exe" -h localhost -p 5432 -U odoo -d ensiasd_erp -t -A -F ' | ' -c "$2" ;;
  *) echo "usage: dev.sh shell|update|tests|start|stop|status|pg"; exit 2 ;;
esac
