# -*- coding: utf-8 -*-
"""Création des comptes de démonstration du projet ENSIASD-ERP.

À exécuter depuis Odoo Shell :
  python odoo-bin shell -c config\odoo_ensiasd.conf -d ensiasd_erp < scripts\setup_demo_users.py

Comptes (environnement de démonstration académique, mot de passe à changer en production) :
  - admin.ensiasd   : Administration scolarité (Admin2026!)
  - a.elmansouri    : Professeur P001 Ahmed El Mansouri (Prof2026!)
  - e2026001        : Étudiant 1 E2026001 GI2 (Etu2026!)
  - e2026023        : Étudiant 2 E2026023 SDIA2 (Etu2026!)
Idempotent : les comptes existants sont laissés inchangés.
"""
import json
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
REPORT = ROOT / "data" / "reports" / "demo_users.json"

Users = env["res.users"].sudo()
result = {}

# Activer le français si nécessaire (chargé mais pas activé lors de la création de la base)
lang_fr = env["res.lang"].sudo().with_context(active_test=False).search([("code", "=", "fr_FR")], limit=1)
if lang_fr and not lang_fr.active:
    lang_fr.write({"active": True})
    env.cr.commit()
    result["langue"] = "fr_FR activé"

g_admin = env.ref("ensiasd_school.group_ensiasd_admin")
g_prof = env.ref("ensiasd_school.group_ensiasd_professeur")
g_etu = env.ref("ensiasd_school.group_ensiasd_etudiant")
g_internal = env.ref("base.group_user")


def creer_ou_verifier(login, nom, password, groups, lien=None):
    user = Users.search([("login", "=", login)], limit=1)
    if user:
        result[login] = "existant"
        return user
    user = Users.create({
        "name": nom,
        "login": login,
        "password": password,
        "email": login,
        "lang": "fr_FR",
        "group_ids": [(6, 0, [g.id for g in groups])],
    })
    result[login] = "créé"
    return user


# 1. Administration scolarité
admin = creer_ou_verifier("admin.ensiasd", "Administration Scolarité ENSIASD", "Admin2026!", [g_internal, g_admin])

# 2. Professeur P001 (El Mansouri Ahmed, GI-101 + GI-103)
prof = env["ensiasd.professeur"].sudo().search([("matricule", "=", "P001")], limit=1)
u_prof = creer_ou_verifier("a.elmansouri", "Ahmed El Mansouri", "Prof2026!", [g_internal, g_prof])
if prof and not prof.user_id:
    prof.write({"user_id": u_prof.id})
    result["lien_professeur"] = "P001 → " + u_prof.login

# 3. Étudiant 1 : E2026001 (GI2)
etu1 = env["ensiasd.etudiant"].sudo().search([("matricule", "=", "E2026001")], limit=1)
u_etu1 = creer_ou_verifier("e2026001", "Alaoui Mohamed", "Etu2026!", [g_internal, g_etu])
if etu1 and not etu1.user_id:
    etu1.write({"user_id": u_etu1.id, "email": "e2026001@etu.ensiasd.ac.ma"})
    result["lien_etudiant1"] = "E2026001 → " + u_etu1.login

# 4. Étudiant 2 : E2026023 (SDIA2)
etu2 = env["ensiasd.etudiant"].sudo().search([("matricule", "=", "E2026023")], limit=1)
u_etu2 = creer_ou_verifier("e2026023", "Nada Sabri", "Etu2026!", [g_internal, g_etu])
if etu2 and not etu2.user_id:
    etu2.write({"user_id": u_etu2.id, "email": "e2026023@etu.ensiasd.ac.ma"})
    result["lien_etudiant2"] = "E2026023 → " + u_etu2.login

# admin interne (id 2) en français + profil administration pour la démo
u_admin_odoo = Users.browse(2)
if not u_admin_odoo.has_group("ensiasd_school.group_ensiasd_admin"):
    u_admin_odoo.write({"group_ids": [(4, g_admin.id)], "lang": "fr_FR"})
    result["admin_odoo"] = "groupe administration ajouté"

env.cr.commit()
REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("COMPTES DE DÉMO :", json.dumps(result, ensure_ascii=False))
