# -*- coding: utf-8 -*-
"""Vérifie qu'aucun secret ne figure dans les fichiers suivis par Git ni dans son historique.

Usage : python -X utf8 scripts/check_secrets.py
Code de sortie : 0 si aucun secret détecté, 1 sinon (utilisable en pré-commit / CI).
Les valeurs des secrets ne sont JAMAIS affichées : seuls les noms de variables et de fichiers
sont rapportés.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Fichiers autorisés à mentionner des identifiants de DÉMONSTRATION (jamais en production)
AUTORISES_DEMO = {
    "README.md", ".env.example", "scripts/setup_demo_users.py",
    "docs/guides/lancement.md", "docs/guides/demo_soutenance.md", "docs/guides/installation.md",
}
MOTIFS_DEMO = re.compile(r"(Admin2026!|Prof2026!|Etu2026!)")
MOTIFS_SECRETS = {
    "cle NVIDIA (nvapi-…)": re.compile(r"nvapi-[A-Za-z0-9_-]{12,}"),
    "cle Google (AIza…)": re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    "cle OpenAI (sk-…)": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    "jeton JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}"),
    "mot de passe en clair dans du code": re.compile(
        r"""(?i)(password|passwd|db_password)\s*[=:]\s*["'][^"'\s$]{4,}["']"""
    ),
}
# Références à des variables d'environnement (ex. PGPASSWORD="$ENSIASD_DB_PASSWORD") :
# le secret reste hors code, seule la référence est présente — légitime.
REFERENCE_VARIABLE = re.compile(r"\$\{?\w")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


# Clés de .env considérées comme de VRAIS secrets (les identifiants de démonstration et les
# réglages numériques ne sont pas des secrets : ils sont publics par définition).
CLE_SECRETE = re.compile(r"KEY|PASSWORD|PASSWD|SECRET|TOKEN")
CLE_EXCLUE = re.compile(r"DEMO_|_MAX_|TIMEOUT")


def secrets_env():
    env_path = ROOT / ".env"
    valeurs = {}
    if env_path.exists():
        for ligne in env_path.read_text(encoding="utf-8").splitlines():
            if "=" in ligne and not ligne.startswith("#"):
                cle, val = ligne.split("=", 1)
                if val.strip() and CLE_SECRETE.search(cle) and not CLE_EXCLUE.search(cle):
                    valeurs[cle.strip()] = val.strip()
    return valeurs


def main():
    fuites = []
    fichiers = [f for f in git("ls-files").stdout.splitlines() if f]

    # 1. Valeurs exactes des secrets de .env dans les fichiers suivis
    for cle, valeur in secrets_env().items():
        for f in fichiers:
            chemin = ROOT / f
            if chemin.is_file() and valeur.encode() in chemin.read_bytes():
                fuites.append(f"valeur de {cle} trouvée dans {f}")

    # 2. Valeurs exactes dans tout l'historique atteignable
    commits = git("rev-list", "--all").stdout.split()
    for cle, valeur in secrets_env().items():
        res = git("grep", "-l", "-F", valeur, *commits)
        for ligne in res.stdout.splitlines():
            fuites.append(f"valeur de {cle} présente dans l'historique : {ligne}")

    # 3. Motifs génériques
    for f in fichiers:
        chemin = ROOT / f
        if not chemin.is_file() or chemin.suffix.lower() in {".png", ".jpg", ".pdf", ".xlsx", ".pptx", ".ico", ".webp"}:
            continue
        try:
            texte = chemin.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for nom, motif in MOTIFS_SECRETS.items():
            for m in motif.finditer(texte):
                extrait = m.group(0)
                if f in AUTORISES_DEMO and MOTIFS_DEMO.search(extrait):
                    continue
                if f == "scripts/check_secrets.py":
                    continue
                if REFERENCE_VARIABLE.search(extrait):
                    continue  # référence à une variable d'environnement, pas un littéral
                fuites.append(f"motif « {nom} » dans {f} (occurrence masquée)")

    if fuites:
        print("ÉCHEC — secrets détectés :")
        for f in fuites:
            print("  -", f)
        return 1
    print(f"OK — aucun secret dans les {len(fichiers)} fichiers suivis ni dans l'historique ({len(commits)} commit(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
