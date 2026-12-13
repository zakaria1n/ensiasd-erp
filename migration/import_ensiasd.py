# -*- coding: utf-8 -*-
"""Import ORM des données nettoyées dans la base Odoo du projet.

À exécuter depuis Odoo Shell (Python bundle d'Odoo) :
  python "C:\Program Files\Odoo 20.0.20261005\server\odoo-bin" shell -c config\odoo_ensiasd.conf -d ensiasd_erp < migration\import_ensiasd.py

Idempotent : chaque enregistrement est recherché par sa clé métier avant création.
Le rapport est écrit dans data/reports/import_report.json.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
CLEAN = ROOT / "data" / "cleaned"
REPORT = ROOT / "data" / "reports" / "import_report.json"

stats = {"created": {}, "skipped": {}, "erreurs": []}


def read_csv(name):
    with open(CLEAN / name, encoding="utf-8-sig") as fh:
        return [r for r in csv.reader(fh) if r]


def get_annee(name):
    An = env["ensiasd.annee"].sudo()
    rec = An.search([("name", "=", name)], limit=1)
    if not rec:
        rec = An.create({"name": name, "est_courante": name == "2026-2027"})
        stats["created"]["annee"] = stats["created"].get("annee", 0) + 1
    else:
        stats["skipped"]["annee"] = stats["skipped"].get("annee", 0) + 1
    return rec


def import_filieres():
    F = env["ensiasd.filiere"].sudo()
    for row in read_csv("filieres.csv")[1:]:
        code, nom, niveau, annee = row
        rec = F.search([("code", "=", code)], limit=1)
        if not rec:
            F.create({"code": code, "name": nom, "niveau": niveau, "annee_id": get_annee(annee).id})
            stats["created"]["filieres"] = stats["created"].get("filieres", 0) + 1
        else:
            stats["skipped"]["filieres"] = stats["skipped"].get("filieres", 0) + 1


def import_modules():
    M = env["ensiasd.module"].sudo()
    for row in read_csv("modules.csv")[1:]:
        code, nom, fil, coef, vol = row[0], row[1], row[2], row[3], row[4]
        rec = M.search([("code", "=", code)], limit=1)
        if not rec:
            M.create({
                "code": code, "name": nom,
                "filiere_id": env["ensiasd.filiere"].sudo().search([("code", "=", fil)], limit=1).id,
                "coefficient": int(float(coef)),
                "volume_horaire": int(float(vol)),
            })
            stats["created"]["modules"] = stats["created"].get("modules", 0) + 1
        else:
            stats["skipped"]["modules"] = stats["skipped"].get("modules", 0) + 1


def _split_pipe(v):
    return [x for x in (v or "").split("|") if x]


def import_professeurs():
    P = env["ensiasd.professeur"].sudo()
    M = env["ensiasd.module"].sudo()
    for row in read_csv("professeurs.csv")[1:]:
        mat, nom, prenom, email, tel, grade, mods = row[0], row[1], row[2], row[3], row[4], row[5], row[6]
        rec = P.search([("matricule", "=", mat)], limit=1)
        module_ids_list = [M.search([("code", "=", c)], limit=1).id for c in _split_pipe(mods)]
        module_ids = [(6, 0, module_ids_list)]
        if not rec:
            P.create({
                "matricule": mat, "nom": nom, "prenom": prenom,
                "email": email or False, "telephone": tel or False,
                "grade": grade, "module_ids": module_ids,
            })
            stats["created"]["professeurs"] = stats["created"].get("professeurs", 0) + 1
        else:
            rec.write({"module_ids": module_ids})
            stats["skipped"]["professeurs"] = stats["skipped"].get("professeurs", 0) + 1


def import_etudiants():
    E = env["ensiasd.etudiant"].sudo()
    for row in read_csv("etudiants.csv")[1:]:
        mat, nom, prenom, email, tel, nais, ville, fil, grp = row
        rec = E.search([("matricule", "=", mat)], limit=1)
        filiere = env["ensiasd.filiere"].sudo().search([("code", "=", fil)], limit=1)
        if not rec:
            E.create({
                "matricule": mat, "nom": nom, "prenom": prenom,
                "email": email or False, "telephone": tel or False,
                "date_naissance": nais, "ville": ville or False,
                "filiere_id": filiere.id, "groupe": grp or False,
            })
            stats["created"]["etudiants"] = stats["created"].get("etudiants", 0) + 1
        else:
            stats["skipped"]["etudiants"] = stats["skipped"].get("etudiants", 0) + 1


def import_seances():
    S = env["ensiasd.seance"].sudo()
    cle = lambda j, h, m, p: (j, round(float(h), 2), m, p)
    existants = {(s.jour, round(s.heure_debut, 2), s.module_id.code, s.professeur_id.matricule) for s in S.search([])}
    for row in read_csv("seances.csv")[1:]:
        jour, hdeb, hfin, mod, fil, prof, salle, typ = row
        if cle(jour, hdeb, mod, prof) in existants:
            stats["skipped"]["seances"] = stats["skipped"].get("seances", 0) + 1
            continue
        try:
            S.create({
                "jour": jour, "heure_debut": float(hdeb), "heure_fin": float(hfin),
                "module_id": env["ensiasd.module"].sudo().search([("code", "=", mod)], limit=1).id,
                "filiere_id": env["ensiasd.filiere"].sudo().search([("code", "=", fil)], limit=1).id,
                "professeur_id": env["ensiasd.professeur"].sudo().search([("matricule", "=", prof)], limit=1).id,
                "salle": salle, "type_seance": typ,
            })
            stats["created"]["seances"] = stats["created"].get("seances", 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"Séance {jour} {mod} {prof}: {err}")


def _import_evaluations(fichier, model_name, prefix_cle):
    Model = env[model_name].sudo()
    existants = set(Model.search([]).mapped("name"))
    for row in read_csv(fichier)[1:]:
        ref, mod, fil, d, hdeb, duree, prof, surveillants, salle = row
        if ref in existants:
            stats["skipped"][model_name] = stats["skipped"].get(model_name, 0) + 1
            continue
        try:
            Model.create({
                "name": ref,
                "module_id": env["ensiasd.module"].sudo().search([("code", "=", mod)], limit=1).id,
                "filiere_id": env["ensiasd.filiere"].sudo().search([("code", "=", fil)], limit=1).id,
                "date_eval": d, "heure_debut": float(hdeb), "duree_heures": float(duree),
                "professeur_id": env["ensiasd.professeur"].sudo().search([("matricule", "=", prof)], limit=1).id,
                "surveillant_ids": [(6, 0, env["ensiasd.professeur"].sudo().search([("matricule", "in", _split_pipe(surveillants))]).ids)],
                "salle": salle,
            })
            stats["created"][model_name] = stats["created"].get(model_name, 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"{model_name} {ref}: {err}")


def import_notes():
    N = env["ensiasd.note"].sudo().with_context(skip_record_rule=True)
    existants = {(n.etudiant_id.matricule, n.module_id.code, n.type, n.session) for n in N.search([])}
    for row in read_csv("notes.csv")[1:]:
        etu, mod, typ, val = row
        cle = (etu, mod, typ, "normale")
        if cle in existants:
            stats["skipped"]["notes"] = stats["skipped"].get("notes", 0) + 1
            continue
        try:
            N.create({
                "etudiant_id": env["ensiasd.etudiant"].sudo().search([("matricule", "=", etu)], limit=1).id,
                "module_id": env["ensiasd.module"].sudo().search([("code", "=", mod)], limit=1).id,
                "type": typ, "valeur": float(val), "session": "normale",
            })
            stats["created"]["notes"] = stats["created"].get("notes", 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"Note {etu}/{mod}/{typ}: {err}")


def calcul_finales():
    res = env["ensiasd.note"].sudo().calculer_notes_finales()
    stats["notes_finales"] = res


import_filieres()
import_modules()
import_professeurs()
import_etudiants()
import_seances()
_import_evaluations("controles.csv", "ensiasd.controle", "CT")
_import_evaluations("examens.csv", "ensiasd.examen", "EX")
import_notes()
calcul_finales()
# synchronisation des événements calendrier pour les évaluations existantes (idempotent)
for _m in ("ensiasd.controle", "ensiasd.examen"):
    env[_m].sudo().search([])._sync_calendar_event()
env.cr.commit()

stats["resume"] = {
    "etudiants_total": env["ensiasd.etudiant"].sudo().search_count([]),
    "professeurs_total": env["ensiasd.professeur"].sudo().search_count([]),
    "modules_total": env["ensiasd.module"].sudo().search_count([]),
    "filieres_total": env["ensiasd.filiere"].sudo().search_count([]),
    "seances_total": env["ensiasd.seance"].sudo().search_count([]),
    "controles_total": env["ensiasd.controle"].sudo().search_count([]),
    "examens_total": env["ensiasd.examen"].sudo().search_count([]),
    "notes_total": env["ensiasd.note"].sudo().search_count([]),
    "contacts_total": env["res.partner"].sudo().search_count(["|", ("comment", "like", "Étudiant"), ("comment", "like", "Professeur")]),
    "employes_total": env["hr.employee"].sudo().search_count([]),
    "evenements_calendrier": env["calendar.event"].sudo().search_count([("name", "like", "Contrôle")]) + env["calendar.event"].sudo().search_count([("name", "like", "Examen")]),
}
stats["horodatage"] = datetime.now().isoformat()
REPORT.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print("IMPORT OK")
print(json.dumps(stats["resume"], ensure_ascii=False, indent=1))
if stats["erreurs"]:
    print("ERREURS:")
    for e in stats["erreurs"][:20]:
        print(" -", e)
