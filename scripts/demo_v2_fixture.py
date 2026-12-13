# -*- coding: utf-8 -*-
"""Jeu de démonstration V2 — année universitaire 2026-2027, chronologie cohérente.

Correctifs de l'audit V2 appliqués au jeu de données :
- A-01 : identité officielle de l'établissement (portée par le module, data/) ;
- A-05 : dates réelles dans la période académique 2026-09-01 → 2027-06-30 ;
- A-16 : une seule fiche contact par personne (contacts + employés) ;
- A-11 : comptes étudiants = PORTAL (accès portail /my, pas de back-office).

Usage (base de test uniquement) :
    python odoo-bin shell -c config -d ensiasd_erp_test --no-http < scripts/demo_v2_fixture.py
Le script refuse toute autre base et COMMIT (contrairement aux sondes d'audit).
"""
import sys

DB = env.cr.dbname
if "ensiasd_erp_test" not in DB:
    raise SystemExit("REFUS : ce jeu de démonstration ne s'exécute que sur ensiasd_erp_test (base courante : %s)" % DB)

import os
from datetime import date, timedelta

Env = env
Aujourdhui = date.today()

# ------------------------------------------------------------ purge du jeu précédent
for modele in ("ensiasd.resume_ia", "ensiasd.support", "ensiasd.note", "ensiasd.surveillance",
               "ensiasd.controle", "ensiasd.examen", "ensiasd.seance", "ensiasd.etudiant",
               "ensiasd.professeur", "ensiasd.module", "ensiasd.filiere"):
    Env[modele].search([]).unlink()
Env["calendar.event"].search([("name", "ilike", "Contrôle %")]).unlink()
Env["calendar.event"].search([("name", "ilike", "Examen %")]).unlink()
print("Jeu précédent purgé.")

# ------------------------------------------------------------ référentiel
annee = Env["ensiasd.annee"].search([("name", "=", "2026-2027")], limit=1)
assert annee, "Année 2026-2027 absente (data du module)"

FILIERES = [
    ("SDBDIA", "Systèmes Distribués, Big Data et Intelligence Artificielle", "1re année du cycle ingénieur"),
    ("IL", "Ingénierie Logicielle", "1re année du cycle ingénieur"),
]
filieres = {}
for code, nom, niveau in FILIERES:
    filieres[code] = Env["ensiasd.filiere"].create({
        "code": code, "name": nom, "niveau": niveau, "annee_id": annee.id})
    print("Filière %s → département %s" % (code, filieres[code].department_id.name))

MODULES = {
    "SDBDIA": [
        ("IA-101", "Fondamentaux de l'intelligence artificielle", 3, 40),
        ("BD-102", "Bases de données avancées", 2, 32),
        ("SYS-103", "Systèmes distribués", 2, 24),
    ],
    "IL": [
        ("GL-201", "Génie logiciel : méthodes et outils", 3, 36),
        ("ALG-202", "Algorithmique avancée", 2, 32),
        ("WEB-203", "Développement web full-stack", 2, 28),
    ],
}
modules = {}
for code_fil, liste in MODULES.items():
    for i, (code, nom, coef, vol) in enumerate(liste):
        modules[code] = Env["ensiasd.module"].create({
            "code": code, "name": nom, "filiere_id": filieres[code_fil].id,
            "coefficient": coef, "volume_horaire": vol,
            "date_debut_cours": date(2026, 9, 14), "date_fin_cours": date(2027, 1, 22),
        })

PROFS = [
    ("P001", "Benali", "Karim", "pes", ["IA-101", "SYS-103"]),
    ("P002", "El Fassi", "Salma", "ph", ["IA-101", "BD-102"]),
    ("P003", "Ouhssine", "Mehdi", "pa", ["GL-201", "ALG-202"]),
    ("P004", "Tazi", "Nadia", "vacataire", ["GL-201", "WEB-203"]),
]
profs = {}
for mat, nom, prenom, grade, mods in PROFS:
    p = Env["ensiasd.professeur"].create({
        "matricule": mat, "nom": nom, "prenom": prenom, "grade": grade,
        "email": "%s.%s@ensiasd.uiz.ac.ma" % (prenom.lower(), nom.lower().replace(" ", "")),
        "telephone": "+212 5 28 55 0" + mat[-1] + "0",
        "module_ids": [(6, 0, [modules[m].id for m in mods])],
    })
    p.action_creer_compte()
    profs[mat] = p

# Un seul contact par personne (A-16) : contrôle
for mat, p in profs.items():
    doublons = Env["res.partner"].search_count([("name", "=", p._nom_complet())])
    assert doublons == 1, "Contact dupliqué pour %s (%s)" % (mat, doublons)

ETUDIANTS = {
    "SDBDIA": [
        ("E2026001", "Amrani", "Yassine", "Taroudant", "G1"),
        ("E2026002", "El Idrissi", "Bouchra", "Agadir", "G1"),
        ("E2026003", "Chafik", "Omar", "Ouled Teïma", "G2"),
        ("E2026004", "Drissi", "Salma", "Taroudant", "G2"),
    ],
    "IL": [
        ("E2026005", "Errahmani", "Anas", "Agadir", "G1"),
        ("E2026006", "Fadili", "Imane", "Taroudant", "G1"),
        ("E2026007", "Guelzim", "Hamza", "Aït Baha", "G2"),
        ("E2026008", "Hakkou", "Nada", "Taroudant", "G2"),
    ],
}
etudiants = {}
mot_de_passe_etu = os.environ.get("ENSIASD_DEMO_PASSWORD_ETU")
for code_fil, liste in ETUDIANTS.items():
    for mat, nom, prenom, ville, groupe in liste:
        e = Env["ensiasd.etudiant"].create({
            "matricule": mat, "nom": nom, "prenom": prenom, "ville": ville, "groupe": groupe,
            "filiere_id": filieres[code_fil].id, "annee_id": annee.id,
            "email": "%s.%s@etu.ensiasd.uiz.ac.ma" % (prenom.lower(), nom.lower().replace(" ", "")),
            "date_naissance": date(2004, 3, 15) + timedelta(days=int(mat[-1]) * 9),
        })
        e.action_creer_compte()
        etudiants[mat] = e

# ------------------------------------------------------------ emploi du temps (créneaux datés)
SEM = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17"]
SEANCES = [
    # (date, début, fin, module, prof, salle, type)
    ("2026-12-14", 8.5, 10.5, "IA-101", "P001", "Amphi A", "cours"),
    ("2026-12-14", 10.5, 12.5, "BD-102", "P002", "Salle 12", "td"),
    ("2026-12-15", 8.5, 10.5, "GL-201", "P003", "Amphi B", "cours"),
    ("2026-12-15", 10.5, 12.5, "WEB-203", "P004", "Labo info 2", "tp"),
    ("2026-12-16", 8.5, 10.5, "SYS-103", "P001", "Salle 8", "cours"),
    ("2026-12-16", 14.0, 16.0, "ALG-202", "P003", "Amphi B", "cours"),
    ("2026-12-17", 8.5, 10.5, "IA-101", "P002", "Labo IA", "tp"),
    ("2026-12-17", 10.5, 12.5, "GL-201", "P004", "Salle 12", "td"),
]
for d, hd, hf, mod, prof, salle, typ in SEANCES:
    Env["ensiasd.seance"].create({
        "date_activite": d, "heure_debut": hd, "heure_fin": hf,
        "module_id": modules[mod].id, "professeur_id": profs[prof].id,
        "salle": salle, "type_seance": typ,
    })

# ------------------------------------------------------------ évaluations (contrôles + examens passés)
EVALS = [
    # contrôles session normale (passés → saisie des notes possible, RG-18)
    ("2026-12-01", 8.5, 1.5, "IA-101", "P001", "Amphi A", "controle", "normale"),
    ("2026-12-02", 8.5, 1.5, "BD-102", "P002", "Salle 12", "controle", "normale"),
    ("2026-12-03", 8.5, 1.5, "SYS-103", "P001", "Salle 8", "controle", "normale"),
    ("2026-12-03", 14.0, 1.5, "GL-201", "P003", "Amphi B", "controle", "normale"),
    ("2026-12-04", 8.5, 1.5, "ALG-202", "P003", "Amphi B", "controle", "normale"),
    ("2026-12-04", 14.0, 1.5, "WEB-203", "P004", "Labo info 2", "controle", "normale"),
    # examens session 1 (passés) — professeurs limités à leurs modules (RG-16)
    ("2026-12-09", 8.5, 2.0, "IA-101", "P002", "Amphi A", "examen", "normale"),
    ("2026-12-10", 8.5, 2.0, "BD-102", "P002", "Amphi A", "examen", "normale"),
    ("2026-12-10", 14.0, 2.0, "SYS-103", "P001", "Amphi A", "examen", "normale"),
    ("2026-12-11", 8.5, 2.0, "GL-201", "P004", "Amphi B", "examen", "normale"),
    ("2026-12-11", 14.0, 2.0, "ALG-202", "P003", "Amphi B", "examen", "normale"),
    ("2026-12-12", 8.5, 2.0, "WEB-203", "P004", "Amphi B", "examen", "normale"),
]
evals_controle, evals_examen = [], []
for d, hd, duree, mod, prof, salle, typ, session in EVALS:
    modele = Env["ensiasd.controle"] if typ == "controle" else Env["ensiasd.examen"]
    ev = modele.create({
        "date_activite": d, "heure_debut": hd, "duree_heures": duree,
        "module_id": modules[mod].id, "professeur_id": profs[prof].id, "salle": salle,
        "session": session,
    })
    (evals_controle if typ == "controle" else evals_examen).append(ev)
    # surveillants : l'autre professeur de la filière (libre à ce créneau)
    coequipiers = [pr for m, pr in profs.items() if pr != profs[prof]
                   and pr.module_ids & modules[mod].filiere_id.module_ids]
    if coequipiers:
        ev.surveillant_ids = [(4, coequipiers[0].id)]

# rattrapages planifiés en janvier (futur → notes interdites avant l'épreuve, RG-18)
# créneaux décalés : la même salle ne peut pas accueillir deux épreuves (RG-20)
for mod, hd in (("BD-102", 8.5), ("ALG-202", 10.5)):
    Env["ensiasd.examen"].create({
        "date_activite": "2027-01-19", "heure_debut": hd, "duree_heures": 2.0,
        "module_id": modules[mod].id,
        "professeur_id": modules[mod].responsable_id.id, "salle": "Amphi A",
        "session": "rattrapage",
    })

# ------------------------------------------------------------ notes (avec 1 absence)
NOTES_CONTROLE = {  # (étudiant, module) → valeur ; "AB" = absence
    ("E2026001", "IA-101"): 12.5, ("E2026001", "BD-102"): 14.0, ("E2026001", "SYS-103"): 11.0,
    ("E2026002", "IA-101"): 15.5, ("E2026002", "BD-102"): 13.0, ("E2026002", "SYS-103"): 12.0,
    ("E2026003", "IA-101"): "AB", ("E2026003", "BD-102"): 9.5, ("E2026003", "SYS-103"): 8.0,
    ("E2026004", "IA-101"): 10.5, ("E2026004", "BD-102"): 12.5, ("E2026004", "SYS-103"): 14.0,
    ("E2026005", "GL-201"): 13.5, ("E2026005", "ALG-202"): 16.0, ("E2026005", "WEB-203"): 11.5,
    ("E2026006", "GL-201"): 9.0, ("E2026006", "ALG-202"): 10.5, ("E2026006", "WEB-203"): 8.5,
    ("E2026007", "GL-201"): 17.0, ("E2026007", "ALG-202"): 15.0, ("E2026007", "WEB-203"): 16.5,
    ("E2026008", "GL-201"): 11.0, ("E2026008", "ALG-202"): "AB", ("E2026008", "WEB-203"): 13.0,
}
NOTES_EXAMEN = {
    ("E2026001", "IA-101"): 13.0, ("E2026001", "BD-102"): 12.0, ("E2026001", "SYS-103"): 10.5,
    ("E2026002", "IA-101"): 16.0, ("E2026002", "BD-102"): 14.5, ("E2026002", "SYS-103"): 13.5,
    ("E2026003", "IA-101"): "AB", ("E2026003", "BD-102"): 8.5, ("E2026003", "SYS-103"): 9.0,
    ("E2026004", "IA-101"): 11.5, ("E2026004", "BD-102"): 13.5, ("E2026004", "SYS-103"): 15.0,
    ("E2026005", "GL-201"): 14.0, ("E2026005", "ALG-202"): 15.5, ("E2026005", "WEB-203"): 12.0,
    ("E2026006", "GL-201"): 10.0, ("E2026006", "ALG-202"): 9.5, ("E2026006", "WEB-203"): 9.0,
    ("E2026007", "GL-201"): 16.5, ("E2026007", "ALG-202"): 14.5, ("E2026007", "WEB-203"): 17.0,
    ("E2026008", "GL-201"): 12.0, ("E2026008", "ALG-202"): "AB", ("E2026008", "WEB-203"): 13.5,
}
notes_creees = absences = 0
for source, type_note in ((NOTES_CONTROLE, "controle"), (NOTES_EXAMEN, "examen")):
    for (mat, mod), val in source.items():
        absent = val == "AB"
        Env["ensiasd.note"].create({
            "etudiant_id": etudiants[mat].id, "module_id": modules[mod].id,
            "type": type_note, "session": "normale",
            "valeur": 0.0 if absent else val, "absent": absent,
        })
        notes_creees += 1
        absences += int(absent)
res = Env["ensiasd.note"].calculer_notes_finales()
print("Notes : %d créées (%d absence(s)) ; finales %d créées / %d mises à jour / %s ignorée(s)"
      % (notes_creees, absences, res["created"], res["updated"], res["skipped"]))

# ------------------------------------------------------------ support pédagogique (PDF généré, pas de résumé simulé)
import base64
import tempfile
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

chemin_pdf = os.path.join(tempfile.gettempdir(), "demo_support_ia101.pdf")
styles = getSampleStyleSheet()
doc = SimpleDocTemplate(chemin_pdf, pagesize=A4)
histoire = [
    Paragraph("IA-101 — Fondamentaux de l'intelligence artificielle", styles["Title"]),
    Paragraph("Chapitre 3 : Recherche heuristique et algorithmes de jeu", styles["Heading2"]),
    Spacer(1, 12),
    Paragraph("Ce chapitre présente les méthodes de recherche heuristique : fonctions d'évaluation, "
              "algorithme A* et ses garanties d'admissibilité, minimax et élagage alpha-bêta, puis "
              "l'approche Monte-Carlo Tree Search utilisée dans les jeux de Go modernes.", styles["BodyText"]),
    Paragraph("Points clés : heuristique admissible, complexité de l'élagage, équilibre exploration "
              "/ exploitation, limites pratiques des méthodes exactes sur les grands espaces d'états.",
              styles["BodyText"]),
]
doc.build(histoire)
support = Env["ensiasd.support"].create({
    "name": "IA-101 — Chapitre 3 : Recherche heuristique",
    "module_id": modules["IA-101"].id,
    "professeur_id": profs["P001"].id,
    "fichier": base64.b64encode(open(chemin_pdf, "rb").read()).decode("ascii"),
    "fichier_nom": "IA101_chapitre3_recherche_heuristique.pdf",
})
support.action_publier()
print("Support publié : %s" % support.name)

# ------------------------------------------------------------ synthèse
print("JEU DE DEMONSTRATION V2 CREE :")
print("  filières=%d modules=%d professeurs=%d étudiants=%d séances=%d évaluations=%d notes=%d"
      % (len(filieres), len(modules), len(profs), len(etudiants), len(SEANCES), len(EVALS) + 2, notes_creees))
env.cr.commit()
print("COMMIT OK — base %s prête pour la navigation et les captures." % DB)
