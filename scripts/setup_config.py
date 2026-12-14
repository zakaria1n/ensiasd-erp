# -*- coding: utf-8 -*-
"""Génère les configurations Odoo dédiées du projet depuis les modèles + .env (secrets hors Git).

  config/odoo_ensiasd.conf       -> instance de démonstration (base ensiasd_erp uniquement)
  config/odoo_ensiasd_test.conf  -> exécution des tests (base précisée par -d en ligne de commande)

Réexécutable sans effet de bord. Aucun secret n'est codé en dur : les valeurs obligatoires
doivent figurer dans .env (copié depuis .env.example), sinon le script refuse de continuer.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIS = ("ENSIASD_DB_PASSWORD", "ENSIASD_DB_ADMIN_PASSWD")


def load_env(path: Path) -> dict:
    env = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            cle, valeur = line.split("=", 1)
            env[cle.strip()] = valeur.strip()
    return env


def main():
    env = load_env(ROOT / ".env")
    manquants = [cle for cle in REQUIS if not env.get(cle)]
    if manquants:
        print("ERREUR : variables manquantes dans .env : " + ", ".join(manquants))
        print("Copiez .env.example vers .env et renseignez-les (jamais dans le code).")
        sys.exit(2)
    substitutions = {
        "%DB_PASSWORD%": env["ENSIASD_DB_PASSWORD"],
        "%ADMIN_PASSWD%": env["ENSIASD_DB_ADMIN_PASSWD"],
        "%ODOO_ROOT%": env.get("ENSIASD_ODOO_ROOT", "C:/Program Files/Odoo 20.0.20261005"),
        "%PROJECT_ROOT%": ROOT.as_posix(),
    }
    for nom in ("odoo_ensiasd.conf", "odoo_ensiasd_test.conf"):
        modele = (ROOT / "config" / (nom + ".example")).read_text(encoding="utf-8")
        contenu = modele
        for cle, valeur in substitutions.items():
            contenu = contenu.replace(cle, valeur)
        (ROOT / "config" / nom).write_text(contenu, encoding="utf-8")
        print(f"config/{nom} generes")


if __name__ == "__main__":
    main()
