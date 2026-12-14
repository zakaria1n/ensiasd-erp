# -*- coding: utf-8 -*-
r"""Import ORM V2 des données nettoyées (data/cleaned_v2/) dans ensiasd_erp.

Différences V2 (audit + modèle V2) :
  - séances DATÉES : les lignes hebdomadaires du système source (Lundi 08:30…)
    sont projetées sur la semaine de cours du 14/12/2026 (décision de mapping
    M-07) — créneaux réels, contrôlés par le moteur RG-09/10/16/17/20 ;
  - notes avec `absent` : la colonne absent=1 provient du nettoyage V2 (AB) ;
  - le rattachement note ↔ évaluation (RG-18) et les notes finales (RG-19)
    sont garantis par le modèle : les évaluations sont importées AVANT les notes
    et le calcul 40/60 est lancé en fin d'import ;
  - idempotent : chaque enregistrement est retrouvé par sa clé métier ; un
    second passage ne crée rien (test d'idempotence V2).

À exécuter depuis Odoo Shell :
  python odoo-bin shell -c config\odoo_ensiasd.conf -d ensiasd_erp < migration\import_ensiasd_v2.py
"""
import csv
import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
CLEAN = ROOT / "data" / "cleaned_v2"
REPORT = ROOT / "data" / "reports" / "import_report_v2.json"

# semaine de cours retenue pour projeter l'emploi du temps hebdomadaire (mapping M-07)
SEMAINE_COURS = {
    "lundi": date(2026, 12, 14), "mardi": date(2026, 12, 15),
    "mercredi": date(2026, 12, 16), "jeudi": date(2026, 12, 17),
    "vendredi": date(2026, 12, 18),
}

stats = {"created": {}, "updated": {}, "skipped": {}, "erreurs": []}


def read_csv(name):
    with open(CLEAN / name, encoding="utf-8-sig") as fh:
        return [r for r in csv.reader(fh) if r]


def _id(model, domain):
    return env[model].sudo().search(domain, limit=1).id


def get_annee():
    """Année 2026-2027 avec sa période ; créée si absente (donnée noupdate du
    module supprimée par un reset, par exemple)."""
    An = env["ensiasd.annee"].sudo()
    rec = An.search([("name", "=", "2026-2027")], limit=1)
    if not rec:
        rec = An.create({"name": "2026-2027", "date_debut": "2026-09-01",
                         "date_fin": "2027-06-30", "est_courante": True})
        stats["created"]["annee"] = stats["created"].get("annee", 0) + 1
    return rec


def import_filieres():
    F = env["ensiasd.filiere"].sudo()
    for row in read_csv("filieres.csv")[1:]:
        code, nom, niveau, annee = row
        if F.search([("code", "=", code)], limit=1):
            stats["skipped"]["filieres"] = stats["skipped"].get("filieres", 0) + 1
            continue
        F.create({"code": code, "name": nom, "niveau": niveau,
                  "annee_id": get_annee().id})
        stats["created"]["filieres"] = stats["created"].get("filieres", 0) + 1


def import_modules():
    M = env["ensiasd.module"].sudo()
    for row in read_csv("modules.csv")[1:]:
        code, nom, fil, coef, vol = row[0], row[1], row[2], row[3], row[4]
        if M.search([("code", "=", code)], limit=1):
            stats["skipped"]["modules"] = stats["skipped"].get("modules", 0) + 1
            continue
        M.create({
            "code": code, "name": nom,
            "filiere_id": _id("ensiasd.filiere", [("code", "=", fil)]),
            "coefficient": int(float(coef)), "volume_horaire": int(float(vol)),
            "date_debut_cours": date(2026, 9, 14), "date_fin_cours": date(2027, 1, 22),
        })
        stats["created"]["modules"] = stats["created"].get("modules", 0) + 1


def _split_pipe(v):
    return [x for x in (v or "").split("|") if x]


def import_professeurs():
    P = env["ensiasd.professeur"].sudo()
    M = env["ensiasd.module"].sudo()
    for row in read_csv("professeurs.csv")[1:]:
        mat, nom, prenom, email, tel, grade, mods = row[:7]
        existant = P.search([("matricule", "=", mat)], limit=1)
        if existant:
            if email and existant.email != email:
                existant.write({"email": email})
                stats["updated"]["professeurs"] = stats["updated"].get("professeurs", 0) + 1
            else:
                stats["skipped"]["professeurs"] = stats["skipped"].get("professeurs", 0) + 1
            continue
        module_ids = [(6, 0, [M.search([("code", "=", c)], limit=1).id
                              for c in _split_pipe(mods)])]
        P.create({"matricule": mat, "nom": nom, "prenom": prenom, "email": email,
                  "telephone": tel, "grade": grade or "vacataire",
                  "module_ids": module_ids})
        stats["created"]["professeurs"] = stats["created"].get("professeurs", 0) + 1


def import_etudiants():
    E = env["ensiasd.etudiant"].sudo()
    for row in read_csv("etudiants.csv")[1:]:
        mat, nom, prenom, email, tel, nais, ville, fil, grp = row[:9]
        existant = E.search([("matricule", "=", mat)], limit=1)
        if existant:
            if email and existant.email != email:
                existant.write({"email": email})
                stats["updated"]["etudiants"] = stats["updated"].get("etudiants", 0) + 1
            else:
                stats["skipped"]["etudiants"] = stats["skipped"].get("etudiants", 0) + 1
            continue
        E.create({"matricule": mat, "nom": nom, "prenom": prenom, "email": email,
                  "telephone": tel, "date_naissance": nais or False, "ville": ville,
                  "filiere_id": _id("ensiasd.filiere", [("code", "=", fil)]),
                  "groupe": grp, "annee_id": get_annee().id})
        stats["created"]["etudiants"] = stats["created"].get("etudiants", 0) + 1


def import_seances():
    """Lignes hebdomadaires → séances datées de la semaine du 14/12/2026 (M-07)."""
    S = env["ensiasd.seance"].sudo()
    existants = {(s.date_activite, round(s.heure_debut, 2), s.module_id.code,
                  s.professeur_id.matricule) for s in S.search([])}
    for row in read_csv("seances.csv")[1:]:
        jour, hdeb, hfin, mod, fil, prof, salle, typ = row[:8]
        date_seance = SEMAINE_COURS[jour]
        cle = (date_seance, round(float(hdeb), 2), mod, prof)
        if cle in existants:
            stats["skipped"]["seances"] = stats["skipped"].get("seances", 0) + 1
            continue
        try:
            S.create({
                "date_activite": date_seance,
                "heure_debut": float(hdeb), "heure_fin": float(hfin),
                "module_id": _id("ensiasd.module", [("code", "=", mod)]),
                "filiere_id": _id("ensiasd.filiere", [("code", "=", fil)]),
                "professeur_id": _id("ensiasd.professeur", [("matricule", "=", prof)]),
                "salle": salle, "type_seance": typ, "annee_id": get_annee().id,
            })
            stats["created"]["seances"] = stats["created"].get("seances", 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"Séance {jour} {mod} {prof}: {err}")


def _import_evaluations(fichier, model_name):
    """Évaluations datées (passées) — importées AVANT les notes pour RG-18."""
    Model = env[model_name].sudo()
    existants = {(e.module_id.code, str(e.date_activite), round(e.heure_debut, 2))
                 for e in Model.search([])}
    for row in read_csv(fichier)[1:]:
        ref, mod, fil, d, hdeb, duree, prof, surveillants, salle = row[:9]
        d = str(d)[:10]  # normalise "2026-11-16 00:00:00" éventuel → ISO
        cle = (mod, d, round(float(hdeb), 2))
        if cle in existants:
            stats["skipped"][model_name] = stats["skipped"].get(model_name, 0) + 1
            continue
        try:
            Model.create({
                "module_id": _id("ensiasd.module", [("code", "=", mod)]),
                "filiere_id": _id("ensiasd.filiere", [("code", "=", fil)]),
                "date_activite": d, "heure_debut": float(hdeb),
                "duree_heures": float(duree),
                "professeur_id": _id("ensiasd.professeur", [("matricule", "=", prof)]),
                "surveillant_ids": [(6, 0, env["ensiasd.professeur"].sudo().search(
                    [("matricule", "in", _split_pipe(surveillants))]).ids)],
                "salle": salle, "session": "normale", "annee_id": get_annee().id,
            })
            stats["created"][model_name] = stats["created"].get(model_name, 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"{model_name} {ref}: {err}")


def import_notes():
    """Notes V2 : colonne absent (AB → absence signalée, RG-18/19 gérés par le modèle)."""
    N = env["ensiasd.note"].sudo()
    existants = {(n.etudiant_id.matricule, n.module_id.code, n.type, n.session)
                 for n in N.search([])}
    for row in read_csv("notes.csv")[1:]:
        etu, mod, typ, val, absent = row[:5]
        cle = (etu, mod, typ, "normale")
        if cle in existants:
            stats["skipped"]["notes"] = stats["skipped"].get("notes", 0) + 1
            continue
        try:
            # savepoint : un refus RG ne laisse aucune ligne partielle
            with env.cr.savepoint():
                N.create({
                    "etudiant_id": _id("ensiasd.etudiant", [("matricule", "=", etu)]),
                    "module_id": _id("ensiasd.module", [("code", "=", mod)]),
                    "type": typ, "session": "normale",
                    "valeur": float(val), "absent": bool(int(absent or 0)),
                })
            stats["created"]["notes"] = stats["created"].get("notes", 0) + 1
        except Exception as err:
            stats["erreurs"].append(f"Note {etu}/{mod}/{typ}: {err}")


import_filieres()
import_modules()
import_professeurs()
import_etudiants()
_import_evaluations("controles.csv", "ensiasd.controle")
_import_evaluations("examens.csv", "ensiasd.examen")
import_seances()          # après les évaluations : le moteur de conflits est complet
import_notes()            # RG-18 : rattachement automatique aux évaluations passées
res = env["ensiasd.note"].sudo().calculer_notes_finales()
stats["notes_finales"] = res

stats["controles_total"] = env["ensiasd.controle"].sudo().search_count([])
stats["examens_total"] = env["ensiasd.examen"].sudo().search_count([])
stats["seances_total"] = env["ensiasd.seance"].sudo().search_count([])
stats["notes_total"] = env["ensiasd.note"].sudo().search_count([])
stats["surveillances_total"] = env["ensiasd.surveillance"].sudo().search_count([])
stats["evenements_agenda"] = env["calendar.event"].sudo().search_count(
    [("name", "ilike", "MGS-%")]) + env["calendar.event"].sudo().search_count(
    [("name", "ilike", "SDB-%")])

json.dump(stats, open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("=== IMPORT V2 ===")
print("créés :", {k: v for k, v in stats["created"].items()})
print("skipped :", {k: v for k, v in stats["skipped"].items()})
print("finales :", stats["notes_finales"])
print("erreurs :", len(stats["erreurs"]), stats["erreurs"][:5])
env.cr.commit()
print("COMMIT OK — rapport : data/reports/import_report_v2.json")
