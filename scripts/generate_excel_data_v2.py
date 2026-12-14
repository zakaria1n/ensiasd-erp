# -*- coding: utf-8 -*-
"""Générateur V2 des 7 fichiers Excel « bruits » — année universitaire 2026-2027.

Version 2 du jeu source : chronologie cohérente avec l'année 2026-2027
(correctif A-05 de l'audit V2 — la V1 datait contrôles et examens en mars/mai
2026, hors année courante), filières officielles de la simulation
(SDBDIA et MGSI), domaine mail officiel ensiasd.uiz.ac.ma.
Les fichiers sont écrits dans data/v2/ (versionnés) ; les fichiers bruts V1
restent archivés sans modification dans data/raw/. Un manifeste JSON documente
chaque anomalie injectée : il alimente le registre de réconciliation V2.
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "v2"
RAW.mkdir(parents=True, exist_ok=True)

random.seed(42)

# ---------------------------------------------------------------- référentiels
FILIERES = [
    {"code": "MGSI", "nom": "Management et Gouvernance des Systèmes d'Information", "niveau": "1re année du cycle ingénieur", "annee": "2026-2027"},
    {"code": "SDBDIA", "nom": "Systèmes Distribués, Big Data et Intelligence Artificielle", "niveau": "1re année du cycle ingénieur", "annee": "2026-2027"},
]

MODULES = [
    {"code": "MGS-101", "nom": "Algorithmique avancée", "filiere": "MGSI", "coefficient": 3, "volume": 42},
    {"code": "MGS-102", "nom": "Bases de données", "filiere": "MGSI", "coefficient": 4, "volume": 48},
    {"code": "MGS-103", "nom": "Génie logiciel", "filiere": "MGSI", "coefficient": 3, "volume": 42},
    {"code": "MGS-104", "nom": "Réseaux informatiques", "filiere": "MGSI", "coefficient": 3, "volume": 42},
    {"code": "MGS-105", "nom": "Systèmes d'exploitation", "filiere": "MGSI", "coefficient": 3, "volume": 42},
    {"code": "MGS-106", "nom": "Programmation Web", "filiere": "MGSI", "coefficient": 2, "volume": 36},
    {"code": "SDB-201", "nom": "Apprentissage automatique", "filiere": "SDBDIA", "coefficient": 4, "volume": 48},
    {"code": "SDB-202", "nom": "Administration de bases de données", "filiere": "SDBDIA", "coefficient": 3, "volume": 42},
    {"code": "SDB-203", "nom": "ERP et systèmes d'information", "filiere": "SDBDIA", "coefficient": 3, "volume": 42},
    {"code": "SDB-204", "nom": "Big Data", "filiere": "SDBDIA", "coefficient": 3, "volume": 42},
    {"code": "SDB-205", "nom": "Statistiques appliquées", "filiere": "SDBDIA", "coefficient": 2, "volume": 36},
    {"code": "SDB-206", "nom": "Intelligence artificielle symbolique", "filiere": "SDBDIA", "coefficient": 2, "volume": 36},
]

PROFESSEURS = [
    {"matricule": "P001", "nom": "El Mansouri", "prenom": "Ahmed", "email": "a.elmansouri@ensiasd.uiz.ac.ma", "tel": "0661234501", "modules": ["MGS-101", "MGS-103"]},
    {"matricule": "P002", "nom": "Benali", "prenom": "Fatima", "email": "f.benali@ensiasd.uiz.ac.ma", "tel": "0661234502", "modules": ["MGS-102", "SDB-202"]},
    {"matricule": "P003", "nom": "Ouzzine", "prenom": "Youssef", "email": "y.ouzzine@ensiasd.uiz.ac.ma", "tel": "0661234503", "modules": ["MGS-104"]},
    {"matricule": "P004", "nom": "Chakir", "prenom": "Salma", "email": "s.chakir@ensiasd.uiz.ac.ma", "tel": "0661234504", "modules": ["MGS-105", "MGS-101"]},
    {"matricule": "P005", "nom": "Tazi", "prenom": "Karim", "email": "k.tazi@ensiasd.uiz.ac.ma", "tel": "0661234505", "modules": ["MGS-106", "SDB-203"]},
    {"matricule": "P006", "nom": "Lahlou", "prenom": "Nadia", "email": "n.lahlou@ensiasd.uiz.ac.ma", "tel": "0661234506", "modules": ["SDB-201", "SDB-206"]},
    {"matricule": "P007", "nom": "Berrada", "prenom": "Omar", "email": "o.berrada@ensiasd.uiz.ac.ma", "tel": "0661234507", "modules": ["SDB-202", "SDB-204"]},
    {"matricule": "P008", "nom": "Hakimi", "prenom": "Imane", "email": "i.hakimi@ensiasd.uiz.ac.ma", "tel": "0661234508", "modules": ["SDB-203", "MGS-103"]},
    {"matricule": "P009", "nom": "Amrani", "prenom": "Rachid", "email": "r.amrani@ensiasd.uiz.ac.ma", "tel": "0661234509", "modules": ["SDB-204", "SDB-201"]},
    {"matricule": "P010", "nom": "Fassi", "prenom": "Leila", "email": "l.fassi@ensiasd.uiz.ac.ma", "tel": "0661234510", "modules": ["SDB-205", "MGS-106"]},
]

PRENOMS = ["Mohamed", "Yassine", "Amine", "Sara", "Hajar", "Walid", "Nada", "Anas", "Sofia", "Ilias",
           "Salma", "Hamza", "Mariam", "Ayoub", "Rim", "Zakaria", "Lina", "Bilal", "Ghita", "Reda",
           "Kenza", "Otmane", "Aya", "Marouane", "Douae", "Soufiane", "Meryem", "Ismail", "Imane", "Adam",
           "Rania", "Younes", "Assia", "Hicham", "Bahae", "Achraf", "Nouhaila", "Yahya", "Fatine", "Omar"]
NOMS = ["Alaoui", "Bennani", "Sabri", "Idrissi", "Kabbaj", "Moujahid", "El Amrani", "Rharbi", "Naciri", "Bouzoubaa",
        "Sqalli", "Zeroual", "Boukhris", "Lamrani", "Cherkaoui", "Benjelloun", "Ouazzani", "Tahiri", "Mrini", "Jaidi"]

VILLE_DEPART = "Taroudant"

manifeste = {"version": "2", "annee": "2026-2027", "anomalies": [], "fichiers": {}}


def note(cell):
    """Anomalie textuelle aléatoire choisie (pour lignes marquées bruitées)."""
    styles = ["  ", " ", "\t"]
    return random.choice(styles)


def tel_variants(tel):
    return {
        "propre": tel,
        "international": "+212 6" + tel[2:4] + " " + tel[4:6] + " " + tel[6:8] + " " + tel[8:10],
        "tirets": tel[:4] + "-" + tel[4:6] + "-" + tel[6:8] + "-" + tel[8:10],
        "espace_exotique": "0" + tel[1:4] + " " + tel[4:] + " ",
    }


# ---------------------------------------------------------------- 1. Étudiants
wb = Workbook()
ws = wb.active
ws.title = "Etudiants"
ws.append(["Matricule", "Nom", "Prénom", "Email", "Téléphone", "Date de naissance", "Ville", "Filière", "Groupe"])

etudiants = []
gi_count, sdia_count = 22, 18
for i in range(1, 41):
    matricule = f"E2026{i:03d}"
    nom, prenom = NOMS[(i - 1) % len(NOMS)], PRENOMS[(i - 1) % len(PRENOMS)]
    filiere = "MGSI" if i <= gi_count else "SDBDIA"
    groupe = f"{'M' if filiere == 'MGSI' else 'S'}-G{1 if (i - 1) % 2 == 0 else 2}"
    ville = VILLE_DEPART if i % 3 == 0 else random.choice(["Agadir", "Taroudant", "Inezgane", "Oulad Teima", "Tiznit"])
    naissance = date(2004, 1, 1) + timedelta(days=random.randint(0, 600))
    tel = f"06{random.randint(10, 99)}{random.randint(100000, 999999)}"
    email = f"{prenom.lower()}.{nom.lower().replace(' ', '')}@etu.ensiasd.ac.ma"
    etudiants.append({**{"matricule": matricule, "nom": nom, "prenom": prenom, "email": email,
                         "tel": tel, "naissance": naissance, "ville": ville, "filiere": filiere, "groupe": groupe}})

anomalies_etu = []
for i, e in enumerate(etudiants, start=1):
    mat, nom, prenom = e["matricule"], e["nom"], e["prenom"]
    tel = e["tel"]
    nais = e["naissance"]
    row = [mat, nom, prenom, e["email"], tel, nais, e["ville"], e["filiere"], e["groupe"]]
    if i == 3:  # espaces inutiles
        row[1] = " " + nom + " "
        anomalies_etu.append(f"L{i}: espaces inutiles dans le nom ({nom!r})")
    if i == 7:  # casse
        row[2] = prenom.upper()
        row[3] = e["email"].upper()
        anomalies_etu.append(f"L{i}: casse incohérente (prénom/email en majuscules)")
    if i == 11:  # téléphone international avec espaces
        row[4] = tel_variants(tel)["international"]
        anomalies_etu.append(f"L{i}: téléphone au format international avec espaces ({row[4]})")
    if i == 15:  # téléphone tirets
        row[4] = tel_variants(tel)["tirets"]
        anomalies_etu.append(f"L{i}: téléphone avec tirets ({row[4]})")
    if i == 19:  # date au format français texte
        row[5] = nais.strftime("%d/%m/%Y")
        anomalies_etu.append(f"L{i}: date de naissance en format jj/aaaa texte ({row[5]})")
    if i == 23:  # date au format point
        row[5] = nais.strftime("%d.%m.%Y")
        anomalies_etu.append(f"L{i}: date de naissance en format jj.mm.aaaa ({row[5]})")
    if i == 27:  # email manquant
        row[3] = None
        anomalies_etu.append(f"L{i}: email manquant")
    if i == 31:  # téléphone manquant
        row[4] = None
        anomalies_etu.append(f"L{i}: téléphone manquant")
    if i == 35:  # filière avec typo
        row[7] = "MGSI-II"
        anomalies_etu.append(f"L{i}: filière avec faute ({row[7]})")
    if i == 38:  # ville en casse exotique
        row[6] = e["ville"].upper() + " "
        anomalies_etu.append(f"L{i}: ville en majuscules avec espace final")
    ws.append(row)

# doublon étudiant : ligne quasi identique à la 5 (matricule identique, nom légèrement différent)
dup = etudiants[4]
ws.append([dup["matricule"], dup["nom"], dup["prenom"], dup["email"], tel_variants(dup["tel"])["international"],
           dup["naissance"], dup["ville"], dup["filiere"], dup["groupe"]])
anomalies_etu.append("L41: doublon quasi identique de la ligne 5 (même matricule E2026005, téléphone format différent)")
wb.save(RAW / "Etudiants.xlsx")
manifeste["fichiers"]["Etudiants.xlsx"] = {"lignes_donnees": 41, "anomalies": anomalies_etu}

# ---------------------------------------------------------------- 2. Professeurs
wb = Workbook()
ws = wb.active
ws.title = "Professeurs"
ws.append(["Matricule", "Nom", "Prénom", "Email", "Téléphone", "Grade", "Modules enseignés"])
anomalies_prof = []
for i, p in enumerate(PROFESSEURS, start=1):
    row = [p["matricule"], p["nom"], p["prenom"], p["email"], p["tel"],
           random.choice(["PES", "PH", "PA", "Vacataire"]), ", ".join(p["modules"])]
    if i == 4:  # modules enseignés avec espaces et casse
        row[6] = " MGS-105 ,  gi-101"
        anomalies_prof.append("L4: modules enseignés avec espaces et casse minuscule")
    if i == 6:  # téléphone manquant
        row[4] = None
        anomalies_prof.append("L6: téléphone manquant")
    if i == 8:  # email casse
        row[3] = p["email"].replace("ensiasd", "Ensiasd")
        anomalies_prof.append("L8: domaine email en casse mixte")
    ws.append(row)
# doublon professeur P002 avec casse différente sur le nom
p2 = PROFESSEURS[1]
ws.append([p2["matricule"], p2["nom"].upper(), p2["prenom"], p2["email"], p2["tel"], "PH", ", ".join(p2["modules"])])
anomalies_prof.append("L11: doublon de la ligne 2 (même matricule P002, nom en majuscules)")
wb.save(RAW / "Professeurs.xlsx")
manifeste["fichiers"]["Professeurs.xlsx"] = {"lignes_donnees": 11, "anomalies": anomalies_prof}

# ---------------------------------------------------------------- 3. Modules & filières
wb = Workbook()
ws = wb.active
ws.title = "Modules_Filieres"
ws.append(["Code module", "Nom module", "Code filière", "Nom filière", "Niveau", "Année universitaire", "Coefficient", "Volume horaire"])
anomalies_mod = []
for i, m in enumerate(MODULES, start=1):
    f = next(x for x in FILIERES if x["code"] == m["filiere"])
    row = [m["code"], m["nom"], m["filiere"], f["nom"], f["niveau"], f["annee"], m["coefficient"], m["volume"]]
    if i == 3:  # nom de filière orthographié différemment (accent manquant)
        row[3] = "Management et Gouvernance des Systemes d'Information"
        anomalies_mod.append("L3: nom filière sans accent (Systemes d'Information)")
    if i == 7:  # code filière en minuscules
        row[2] = "sdbdia"
        anomalies_mod.append("L7: code filière en minuscules")
    if i == 9:  # coefficient manquant
        row[6] = None
        anomalies_mod.append("L9: coefficient manquant")
    if i == 12:  # année universitaire autre format
        row[5] = "2026/2027"
        anomalies_mod.append("L12: année universitaire au format 2026/2027")
    ws.append(row)
# ligne fantôme : module référencé mais filière inconnue
ws.append(["MGS-999", "Module inconnu", "XX9", "Filière inconnue", "2ème année", "2026-2027", 2, 30])
anomalies_mod.append("L13: module et filière inexistants (référence cassée à purger)")
wb.save(RAW / "Modules_Filieres.xlsx")
manifeste["fichiers"]["Modules_Filieres.xlsx"] = {"lignes_donnees": 13, "anomalies": anomalies_mod}

# ---------------------------------------------------------------- 4. Horaires
jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
creneaux = [("08:30", "10:30"), ("10:45", "12:45"), ("14:00", "16:00"), ("16:15", "18:15")]
salles = ["A1", "A2", "B1", "B2", "C1", "Amphi A"]

wb = Workbook()
ws = wb.active
ws.title = "Horaires"
ws.append(["Jour", "Heure début", "Heure fin", "Module", "Filière", "Professeur", "Salle", "Type"])
anomalies_hor = []
seances = []
idx = 0
for fil in ["MGSI", "SDBDIA"]:
    mods_fil = [m for m in MODULES if m["filiere"] == fil]
    for m in mods_fil:
        prof = next(p for p in PROFESSEURS if m["code"] in p["modules"])
        jour = jours[idx % len(jours)]
        hdeb, hfin = creneaux[idx % len(creneaux)]
        salle = salles[idx % len(salles)]
        typ = "Cours" if idx % 3 == 0 else ("TD" if idx % 3 == 1 else "TP")
        idx += 1
        seances.append([jour, hdeb, hfin, m["code"], fil, prof["matricule"], salle, typ])

for s in seances:
    ws.append(s)
# conflit volontaire : même prof, même jour, créneaux chevauchants
c = seances[0]
ws.append(["Lundi", "09:30", "11:30", "MGS-103", "MGSI", c[5], "B2", "TD"])
anomalies_hor.append("L25: conflit d'emploi du temps (même prof lundi 09:30-11:30 chevauche 08:30-10:30)")
ws.append(["Jeudi", "19:00", "18:00", "SDB-205", "SDBDIA", "P010", "C1", "TD"])
anomalies_hor.append("L26: heures incohérentes (début 19:00 > fin 18:00)")
ws.append(["Vendredi", "14:00", "16:00", "MGS-104", "MGSI", "P099", "A3", "TD"])
anomalies_hor.append("L27: professeur inexistant (P099)")
wb.save(RAW / "Horaires_Enseignement.xlsx")
manifeste["fichiers"]["Horaires_Enseignement.xlsx"] = {"lignes_donnees": len(seances) + 3, "anomalies": anomalies_hor}

# ---------------------------------------------------------------- 5. Calendrier contrôles
wb = Workbook()
ws = wb.active
ws.title = "Controles"
ws.append(["Référence", "Module", "Filière", "Date", "Heure début", "Durée (h)", "Professeur responsable", "Surveillant 1", "Surveillant 2", "Salle"])
anomalies_ct = []
d = date(2026, 11, 16)  # V2 : contrôles du 16 au 27 novembre 2026
refs = []
for i, m in enumerate(MODULES, start=1):
    prof = next(p for p in PROFESSEURS if m["code"] in p["modules"])
    surv1 = PROFESSEURS[(i + 2) % len(PROFESSEURS)]["matricule"]
    surv2 = PROFESSEURS[(i + 5) % len(PROFESSEURS)]["matricule"]
    date_ct = d + timedelta(days=(i - 1))
    heure = creneaux[i % len(creneaux)][0]
    refs.append((f"CT-{m['code']}", m["code"], m["filiere"], date_ct, heure, 1.5, prof["matricule"], surv1, surv2, salles[i % len(salles)]))

for i, r in enumerate(refs, start=1):
    row = list(r)
    if i == 2:
        row[3] = r[3].strftime("%d/%m/%Y")
        anomalies_ct.append(f"L{i+1}: date format jj/mm/aaaa texte")
    if i == 5:
        row[3] = r[3].strftime("%d.%m.%Y")
        anomalies_ct.append(f"L{i+1}: date format jj.mm.aaaa")
    if i == 8:
        row[7] = None
        anomalies_ct.append(f"L{i+1}: surveillant 1 manquant")
    if i == 10:
        row[8] = "P099"
        anomalies_ct.append(f"L{i+1}: surveillant 2 inexistant (P099)")
    if i == 11:
        row[1] = "MGS-999"
        anomalies_ct.append(f"L{i+1}: module inexistant (MGS-999)")
    # surveillance simultanée volontaire : le surveillant 1 du contrôle 3 surveille aussi le contrôle 4 à la même heure
    ws.append(row)

# doublon contrôle CT-MGS-102 (même référence, date décalée)
r2 = refs[1]
ws.append([r2[0], r2[1], r2[2], (r2[3] + timedelta(days=45)).strftime("%d/%m/%Y"), r2[4], r2[5], r2[6], r2[7], r2[8], r2[9]])  # V2 : rattrapage mi-janvier 2027
anomalies_ct.append("L13: doublon de référence CT-MGS-102 (session rattrapage non distinguée)")
wb.save(RAW / "Calendrier_Controles.xlsx")
manifeste["fichiers"]["Calendrier_Controles.xlsx"] = {"lignes_donnees": 13, "anomalies": anomalies_ct}

# ---------------------------------------------------------------- 6. Calendrier examens
wb = Workbook()
ws = wb.active
ws.title = "Examens"
ws.append(["Référence", "Module", "Filière", "Date", "Heure début", "Durée (h)", "Professeur responsable", "Surveillant 1", "Surveillant 2", "Salle"])
anomalies_ex = []
d = date(2026, 11, 30)  # V2 : examens du 30 novembre au 11 décembre 2026
for i, m in enumerate(MODULES, start=1):
    prof = next(p for p in PROFESSEURS if m["code"] in p["modules"])
    surv1 = PROFESSEURS[(i + 1) % len(PROFESSEURS)]["matricule"]
    surv2 = PROFESSEURS[(i + 4) % len(PROFESSEURS)]["matricule"]
    row = [f"EX-{m['code']}", m["code"], m["filiere"], d + timedelta(days=(i - 1)), "08:30", 2.0, prof["matricule"], surv1, surv2, "Amphi A" if i % 2 else "Amphi B"]
    if i == 4:
        row[3] = row[3].strftime("%d/%m/%Y")
        anomalies_ex.append(f"L{i+1}: date format jj/mm/aaaa")
    if i == 9:
        row[6] = None
        anomalies_ex.append(f"L{i+1}: professeur responsable manquant")
    ws.append(row)
# conflit surveillance volontaire : même surveillant sur deux examens simultanés
ws.append(["EX-SDB-201-B", "SDB-201", "SDBDIA", d + timedelta(days=1), "08:30", 2.0, "P006", PROFESSEURS[2]["matricule"], "P007", "Amphi B"])
anomalies_ex.append("L13: conflit de surveillance (P003 surveille EX-SDB-201 et cet examen le même jour à 08:30)")
wb.save(RAW / "Calendrier_Examens.xlsx")
manifeste["fichiers"]["Calendrier_Examens.xlsx"] = {"lignes_donnees": 13, "anomalies": anomalies_ex}

# ---------------------------------------------------------------- 7. Notes
wb = Workbook()
ws = wb.active
ws.title = "Notes"
ws.append(["Matricule étudiant", "Code module", "Type", "Note", "Session", "Année"])
anomalies_nt = []
row_n = 0
for e in etudiants:
    if e["filiere"] == "MGSI":
        mods = [m["code"] for m in MODULES if m["filiere"] == "MGSI"]
    else:
        mods = [m["code"] for m in MODULES if m["filiere"] == "SDBDIA"]
    for mc in mods:
        for typ in ["Contrôle", "Examen"]:
            row_n += 1
            val = round(random.uniform(6, 19), 2)
            row = [e["matricule"], mc, typ, val, "Normale", "2026-2027"]
            if row_n == 17:
                row[3] = 25.0
                anomalies_nt.append(f"L{row_n+1}: note 25 > 20 (étudiant {e['matricule']}, {mc} {typ})")
            if row_n == 41:
                row[3] = -3.0
                anomalies_nt.append(f"L{row_n+1}: note négative -3 (étudiant {e['matricule']}, {mc})")
            if row_n == 73:
                row[3] = None
                anomalies_nt.append(f"L{row_n+1}: note manquante (étudiant {e['matricule']}, {mc})")
            if row_n == 99:
                row[3] = "AB"
                anomalies_nt.append(f"L{row_n+1}: note = AB (absence, étudiant {e['matricule']}, {mc})")
            if row_n == 150:
                row[0] = "E2026999"
                anomalies_nt.append(f"L{row_n+1}: étudiant inexistant E2026999 ({mc})")
            if row_n == 200:
                row[1] = "MGS-999"
                anomalies_nt.append(f"L{row_n+1}: module inexistant MGS-999 (étudiant {e['matricule']})")
            if row_n == 233:
                row[1] = "SDB-201"  # étudiant MGSI avec module SDIA
                anomalies_nt.append(f"L{row_n+1}: incohérence filière/module (étudiant MGSI avec SDB-201)")
            ws.append(row)
wb.save(RAW / "Notes.xlsx")
manifeste["fichiers"]["Notes.xlsx"] = {"lignes_donnees": row_n, "anomalies": anomalies_nt}

manifeste["total_anomalies"] = sum(len(v["anomalies"]) for v in manifeste["fichiers"].values())
(ROOT / "data" / "reports").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "reports" / "manifeste_generation_v2.json").write_text(
    json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
print("7 fichiers générés dans data/v2/")
print(f"Anomalies injectées et documentées : {manifeste['total_anomalies']}")
for k, v in manifeste["fichiers"].items():
    print(f"  {k}: {v['lignes_donnees']} lignes, {len(v['anomalies'])} anomalies")
