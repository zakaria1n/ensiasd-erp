# -*- coding: utf-8 -*-
"""Création / mise en cohérence des comptes de démonstration V2 du projet ENSIASD-ERP.

À exécuter depuis Odoo Shell (avec les variables .env chargées) :
  python odoo-bin shell -c config\\odoo_ensiasd.conf -d ensiasd_erp < scripts\\setup_demo_users.py

Comptes de démonstration (environnement académique local uniquement) :
  - admin.ensiasd                        : Administration scolarité
  - a.elmansouri@ensiasd.uiz.ac.ma       : Professeur P001 (MGS-101, MGS-103)
  - n.lahlou@ensiasd.uiz.ac.ma           : Professeur P006 (SDB-201, SDB-206)
  - mohamed.alaoui@etu.ensiasd.uiz.ac.ma : Étudiant E2026001 (filière MGSI, portail /my)
  - aya.sabri@etu.ensiasd.uiz.ac.ma      : Étudiant E2026023 (filière SDBDIA, portail /my)
Idempotent : réexécutable sans duplication.
"""
import json
import os
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
REPORT = ROOT / "data" / "reports" / "demo_users.json"


def _load_dotenv(path: Path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_load_dotenv(ROOT / ".env")

Users = env["res.users"].sudo()
result = {}

lang_fr = env["res.lang"].sudo().with_context(active_test=False).search([("code", "=", "fr_FR")], limit=1)
if lang_fr and not lang_fr.active:
    lang_fr.write({"active": True})
    result["langue"] = "fr_FR activé"

g_admin = env.ref("ensiasd_school.group_ensiasd_admin")
g_prof = env.ref("ensiasd_school.group_ensiasd_professeur")
g_etu = env.ref("ensiasd_school.group_ensiasd_etudiant")
g_internal = env.ref("base.group_user")
g_portal = env.ref("base.group_portal")

pwd_admin = os.environ.get("ENSIASD_DEMO_PASSWORD_ADMIN") or "Admin2026!"
pwd_prof = os.environ.get("ENSIASD_DEMO_PASSWORD_PROF") or "Prof2026!"
pwd_etu = os.environ.get("ENSIASD_DEMO_PASSWORD_ETU") or "Etu2026!"

# 1. Administration scolarité
admin = Users.search([("login", "=", "admin.ensiasd")], limit=1)
if not admin:
    admin = Users.create({
        "name": "Administration Scolarité ENSIASD",
        "login": "admin.ensiasd",
        "password": pwd_admin,
        "email": "scolarite@ensiasd.uiz.ac.ma",
        "lang": "fr_FR",
        "tz": "Africa/Casablanca",
        "group_ids": [(6, 0, [g_internal.id, g_admin.id])],
    })
    result["admin.ensiasd"] = "créé"
else:
    admin.write({
        "password": pwd_admin,
        "group_ids": [(6, 0, [g_internal.id, g_admin.id])],
        "lang": "fr_FR",
    })
    result["admin.ensiasd"] = "vérifié"


def _lier_ou_creer_personne(model, matricule, groupe, pwd, old_logins=()):
    rec = env[model].sudo().search([("matricule", "=", matricule)], limit=1)
    if not rec:
        result[matricule] = "fiche introuvable"
        return
    # Recherche d'un compte existant (email courant, ou ancien domaine .ac.ma)
    candidats = [rec.email] + [
        rec.email.replace(".uiz.ac.ma", ".ac.ma") if rec.email else ""
    ] + list(old_logins)
    user = Users.search([("login", "in", [c for c in candidats if c])], limit=1)
    is_portal = (groupe == g_etu)
    target_groups = [g_portal.id, groupe.id] if is_portal else [g_internal.id, groupe.id]
    if user:
        user.write({
            "name": rec._nom_complet(),
            "login": rec.email,
            "email": rec.email,
            "partner_id": rec.partner_id.id,
            "password": pwd,
            "lang": "fr_FR",
            "tz": "Africa/Casablanca",
            "group_ids": [(6, 0, target_groups)],
        })
        rec.write({"user_id": user.id})
        if hasattr(rec, "employee_id") and rec.employee_id and rec.employee_id.user_id != user:
            rec.employee_id.write({"user_id": user.id})
        result[rec.email] = f"lié à {matricule} (existant mis à jour)"
    else:
        rec.action_creer_compte()
        if rec.user_id:
            rec.user_id.write({"password": pwd, "group_ids": [(6, 0, target_groups)]})
        result[rec.email] = f"créé et lié à {matricule}"


# 2. Professeurs démo
_lier_ou_creer_personne("ensiasd.professeur", "P001", g_prof, pwd_prof)
_lier_ou_creer_personne("ensiasd.professeur", "P006", g_prof, pwd_prof)

# 3. Étudiants démo (1 MGSI + 1 SDBDIA, profil PORTAL)
_lier_ou_creer_personne("ensiasd.etudiant", "E2026001", g_etu, pwd_etu)
_lier_ou_creer_personne("ensiasd.etudiant", "E2026023", g_etu, pwd_etu)

# Admin technique Odoo (id=2) : groupe admin ENSIASD + français
u_admin_odoo = Users.browse(2)
if u_admin_odoo.exists():
    if not u_admin_odoo.has_group("ensiasd_school.group_ensiasd_admin"):
        u_admin_odoo.write({"group_ids": [(4, g_admin.id)]})
    result["admin_odoo"] = "ok"

env.cr.commit()
REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("COMPTES DE DÉMO V2 :", json.dumps(result, ensure_ascii=False))
