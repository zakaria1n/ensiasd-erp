# -*- coding: utf-8 -*-
"""Génère docs/stats/project_stats.json depuis la base réelle ensiasd_erp et les rapports V2.

Source unique des statistiques pour le rapport académique V2, TRACEABILITY.md et les guides.
À exécuter depuis Odoo Shell :
  python odoo-bin shell -c config\\odoo_ensiasd.conf -d ensiasd_erp --no-http < scripts\\generate_stats.py
"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
OUT = ROOT / "docs" / "stats" / "project_stats.json"
OUT.parent.mkdir(parents=True, exist_ok=True)


def _load_json(rel):
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


cleaning = _load_json("data/reports/cleaning_report_v2.json")
imp = _load_json("data/reports/import_report_v2.json")
manifeste = _load_json("data/reports/manifeste_generation_v2.json")
registre = _load_json("data/reports/registre_reconciliation_v2.json")

# Dernier log de test (lecture UTF-16 ou UTF-8)
test_stats = {"total": 0, "echecs": 0, "erreurs": 0, "log": None}
logs_tests = sorted((ROOT / "logs").glob("tests_*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
if logs_tests:
    latest = logs_tests[0]
    raw = latest.read_bytes()
    txt = raw.decode("utf-16", errors="ignore") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8", errors="ignore")
    matches = re.findall(r"(\d+) failed, (\d+) error\(s\) of (\d+) tests", txt)
    if matches:
        f_cnt, e_cnt, t_cnt = matches[-1]
        test_stats = {"total": int(t_cnt), "echecs": int(f_cnt), "erreurs": int(e_cnt), "log": latest.name}

filieres_data = []
for fil in env["ensiasd.filiere"].sudo().search([], order="code"):
    profs_fil = env["ensiasd.professeur"].sudo().search([("module_ids.filiere_id", "=", fil.id)])
    filieres_data.append({
        "code": fil.code,
        "nom": fil.name,
        "etudiants": env["ensiasd.etudiant"].sudo().search_count([("filiere_id", "=", fil.id)]),
        "modules": env["ensiasd.module"].sudo().search_count([("filiere_id", "=", fil.id)]),
        "professeurs": len(profs_fil),
        "moyenne": round(fil.moyenne_generale, 2),
        "taux_reussite": round(fil.taux_reussite, 1),
    })

Note = env["ensiasd.note"].sudo()
n_ctrl = Note.search_count([("type", "=", "controle")])
n_exam = Note.search_count([("type", "=", "examen")])
n_fin = Note.search_count([("type", "=", "finale")])
n_total = Note.search_count([])
n_ab = Note.search_count([("absent", "=", True)])
n_valides = Note.search_count([("type", "=", "finale"), ("valeur", ">=", 10.0)])

# Paires (étudiant, module) attendues dans la filière de chaque étudiant
paires_attendues = sum(
    env["ensiasd.module"].sudo().search_count([("filiere_id", "=", e.filiere_id.id)])
    for e in env["ensiasd.etudiant"].sudo().search([])
)

stats = {
    "genere_le": str(date.today()),
    "base": env.cr.dbname,
    "annee": "2026-2027",
    "filieres": filieres_data,
    "etudiants": env["ensiasd.etudiant"].sudo().search_count([]),
    "professeurs": env["ensiasd.professeur"].sudo().search_count([]),
    "modules": env["ensiasd.module"].sudo().search_count([]),
    "seances_datees": env["ensiasd.seance"].sudo().search_count([]),
    "controles": env["ensiasd.controle"].sudo().search_count([]),
    "examens": env["ensiasd.examen"].sudo().search_count([]),
    "surveillances": env["ensiasd.surveillance"].sudo().search_count([]),
    "notes_controle": n_ctrl,
    "notes_examen": n_exam,
    "notes_importees": n_ctrl + n_exam,
    "notes_finales": n_fin,
    "notes_total_base": n_total,
    "absences_signalees": n_ab,
    "modules_valides": n_valides,
    "paires_etudiant_module_attendues": paires_attendues,
    "paires_sans_note_finale": paires_attendues - n_fin,
    "refus_rg18_import": len(imp.get("erreurs", [])),
    "evenements_agenda": env["calendar.event"].sudo().search_count([("name", "ilike", "MGS-%")])
    + env["calendar.event"].sudo().search_count([("name", "ilike", "SDB-%")]),
    "contacts_scolaires": env["ensiasd.etudiant"].sudo().search_count([("partner_id", "!=", False)])
    + env["ensiasd.professeur"].sudo().search_count([("partner_id", "!=", False)]),
    "employes": env["hr.employee"].sudo().search_count([]),
    "departements": env["hr.department"].sudo().search_count([("name", "in", [f["nom"] for f in filieres_data])]),
    "supports": env["ensiasd.support"].sudo().search_count([]),
    "resumes_ia": env["ensiasd.resume_ia"].sudo().search_count([]),
    "resumes_ia_publies": env["ensiasd.resume_ia"].sudo().search_count([("etat", "=", "publie")]),
    "tests": test_stats,
    "migration": {
        "source": f"data/v2 (7 fichiers, {manifeste.get('total_anomalies', 0)} anomalies injectées)",
        "lignes_brutes_total": sum(v.get("lignes_brutes", 0) for v in cleaning.get("fichiers", {}).values()),
        "corrections_journal": cleaning.get("resume", {}).get("total_corrections", 0),
        "corrections_domaine_mail": cleaning.get("resume", {}).get("corrections_domaine_mail", 0),
        "rejets_lignes_nettoyage": cleaning.get("resume", {}).get("total_rejets", 0),
        "decisions_registre": registre.get("total_decisions", 0),
        "refus_rg18_import": len(imp.get("erreurs", [])),
        "finales_calculees": n_fin,
        "finales_ignorees_calcul": imp.get("notes_finales", {}).get("skipped", 0),
    },
}

OUT.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print("PROJECT_STATS REGENERE ->", OUT)
print(json.dumps(stats, ensure_ascii=False, indent=2))
