# -*- coding: utf-8 -*-
"""Génère config/odoo_ensiasd.conf depuis le modèle et .env (mots de passe hors Git).

Réexécutable sans effet de bord : réécrit simplement la config concrète.
Aucun secret n'est codé en dur : les valeurs obligatoires doivent figurer dans .env
(copié depuis .env.example). Le script refusera de générer une configuration incomplète.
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
    modele = (ROOT / "config" / "odoo_ensiasd.conf.example").read_text(encoding="utf-8")
    contenu = (modele.replace("%DB_PASSWORD%", env["ENSIASD_DB_PASSWORD"])
                    .replace("%ADMIN_PASSWD%", env["ENSIASD_DB_ADMIN_PASSWD"]))
    (ROOT / "config" / "odoo_ensiasd.conf").write_text(contenu, encoding="utf-8")
    print("config/odoo_ensiasd.conf generee (secrets lus depuis .env)")


if __name__ == "__main__":
    main()
