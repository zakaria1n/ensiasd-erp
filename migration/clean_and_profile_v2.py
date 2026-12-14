# -*- coding: utf-8 -*-
"""Profilage + nettoyage V2 des 7 fichiers Excel bruts (data/v2/, année 2026-2027).

Produit :
  data/cleaned_v2/*.csv       : jeux de données nettoyés (entrées d'import ORM V2)
  data/rejected_v2/*.csv      : lignes rejetées avec motif
  data/reports/profile_v2_*.json        : profilage de chaque fichier
  data/reports/cleaning_report_v2.json  : statistiques, journal complet ET
    registre de réconciliation exhaustif (fichier / ligne / colonne / valeur
    initiale / décision / statut final) alimentant la documentation V2.

Réexécutable : part toujours des fichiers data/v2/, écrase les sorties.
Les fichiers bruts V1 (data/raw/) restent archivés, jamais relus ici.
Exécution : python -I migration/clean_and_profile_v2.py
"""
import json
import re
from datetime import date, datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "v2"
CLEAN = ROOT / "data" / "cleaned_v2"
REJECT = ROOT / "data" / "rejected_v2"
REPORTS = ROOT / "data" / "reports"
for d in (CLEAN, REJECT, REPORTS):
    d.mkdir(parents=True, exist_ok=True)

JOURS = {"lundi": "lundi", "mardi": "mardi", "mercredi": "mercredi", "jeudi": "jeudi", "vendredi": "vendredi", "samedi": "samedi"}
CODES_FILIERES = {"MGSI", "SDBDIA"}
GRADE_MAP = {"PES": "pes", "PH": "ph", "PA": "pa", "VACATAIRE": "vacataire"}

registre = []  # registre de réconciliation exhaustif V2

def enregistrer(fichier, ligne, colonne, valeur_initiale, decision, statut, motif=""):
    """Une ligne du registre de réconciliation : traçabilité complète V2."""
    registre.append({
        "fichier": fichier, "ligne": ligne, "colonne": colonne,
        "valeur_initiale": str(valeur_initiale) if valeur_initiale is not None else None,
        "decision": decision, "statut_final": statut, "motif": motif,
    })

def enregistrer_corr(message):
    """Trace une CORRECTION (journal texte V1) dans le registre de réconciliation."""
    m = re.match(r"([A-Za-zÀ-ſ_]+) L(\d+): (.*)", message)
    fichier, ligne, detail = (m.group(1), int(m.group(2)), m.group(3)) if m else ("?", 0, message)
    registre.append({
        "fichier": fichier, "ligne": ligne, "colonne": "cellule",
        "valeur_initiale": None, "decision": detail,
        "statut_final": "CORRIGE", "motif": "normalisation/qualification (règle de nettoyage V2)",
    })
    report["corrections"].append(message)

report = {
    "version": "2",
    "source": "data/v2 (année universitaire 2026-2027)",
    "fichiers": {},
    "corrections": [],
    "rejets": [],
    "regles_transformation": [
        "Suppression des espaces superflus (début/fin/doubles internes) sur tous les champs texte.",
        "Noms/prénoms : normalisation en casse Titre. Emails : minuscules.",
        "Téléphones : conservation des chiffres uniquement ; +212 → 0 ; format cible 06XXXXXXXX.",
        "Dates : formats acceptés objet date Excel, ISO (aaaa-mm-jj), jj/mm/aaaa, jj.mm.aaaa.",
        "Codes filière : normalisation en majuscules contre le référentiel {MGSI, SDBDIA}.",
        "Modules enseignés : découpage sur virgules, suppression des espaces, normalisation de casse.",
        "Heures : format hh:mm converti en flottant (08:30 → 8.5).",
        "Notes 'AB' (absence) : CONSERVÉES avec absent=1 et valeur 0 — l'absence est "
        "modélisée et ne vaut pas zéro (hypothèse du projet, correctif audit V2).",
        "Notes hors [0, 20] : rejetées. Notes manquantes : rejetées.",
        "Doublons de matricule : première occurrence conservée, suivantes rejetées.",
        "Références inexistantes (étudiant, module, professeur, filière) : lignes rejetées.",
        "Conflits d'horaires bruts : lignes rejetées (ambiguïté non résoluble automatiquement).",
    ],
}


def read_sheet(filename, sheet=None):
    wb = openpyxl.load_workbook(RAW / filename, data_only=True, read_only=True)
    ws = wb[sheet] if sheet else wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    header = [str(h).strip() if h is not None else "" for h in rows[0]]
    data = []
    for i, row in enumerate(rows[1:], start=2):
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        data.append(dict(zip(header, row)))
    return header, data


def norm_text(v):
    if v is None:
        return ""
    return re.sub(r"\s+", " ", str(v)).strip()


def norm_case_name(v):
    return norm_text(v).title()


def norm_email(v):
    v = norm_text(v).lower()
    if v:
        v = re.sub(r"@(etu\.)?ensiasd\.ac\.ma$", r"@\1ensiasd.uiz.ac.ma", v)  # domaine officiel (A-01)
    return v


def norm_phone(v):
    if v is None:
        return ""
    digits = re.sub(r"[^0-9+]", "", str(v))
    digits = digits.replace("+212", "0")
    return digits


def norm_date(v):
    """Retourne une date ISO ou None si non interprétable."""
    if v is None:
        return None
    if isinstance(v, datetime):
        return v.date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    s = norm_text(v)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def norm_heure(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    s = norm_text(v).replace("h", ":")
    m = re.match(r"^(\d{1,2}):(\d{2})$", s)
    if m:
        return round(int(m.group(1)) + int(m.group(2)) / 60.0, 2)
    return None


def write_csv(path, header, rows):
    import csv

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def json_write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def profile_file(filename, header, rows):
    prof = {"colonnes": header, "lignes": len(rows), "valeurs_manquantes_par_colonne": {}, "exemples_formats": {}}
    for col in header:
        manq = sum(1 for r in rows if r.get(col) in (None, ""))
        if manq:
            prof["valeurs_manquantes_par_colonne"][col] = manq
    for col in header:
        ex = [r.get(col) for r in rows[:5] if r.get(col) not in (None, "")]
        if ex:
            prof["exemples_formats"][col] = [str(e) for e in ex[:3]]
    json_write(REPORTS / f"profile_{Path(filename).stem}.json", prof)
    report["fichiers"][filename] = {"lignes_brutes": len(rows)}


# ================================================================ 1. ÉTUDIANTS
f = "Etudiants.xlsx"
header, rows = read_sheet(f)
profile_file(f, header, rows)
clean_rows, rej_rows = [], []
seen_mat = {}
filiere_correction = {"MGSI-II": "MGSI"}
stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
DEMANDE_GROUPE = {"M": "MGSI", "S": "SDBDIA"}  # préfixe du champ Groupe → filière
for idx, r in enumerate(rows, start=1):
    motif_ligne = []
    mat = norm_text(r.get("Matricule"))
    nom = norm_case_name(r.get("Nom"))
    prenom = norm_case_name(r.get("Prénom"))
    raw_email = norm_text(r.get("Email")).lower()
    email = norm_email(r.get("Email"))
    tel = norm_phone(r.get("Téléphone"))
    nais = norm_date(r.get("Date de naissance"))
    ville = norm_case_name(r.get("Ville"))
    fil = norm_text(r.get("Filière")).upper()
    grp = norm_text(r.get("Groupe"))

    if fil not in CODES_FILIERES:
        # correction fondée sur l'évidence du champ Groupe (ex : M-G1 → MGSI, S-G1 → SDBDIA) ;
        # sans évidence exploitable, la ligne est rejetée (information ambiguë non corrigée silencieusement)
        grp_prefix = grp[:1].upper()
        cible = DEMANDE_GROUPE.get(grp_prefix)
        if cible:
            enregistrer_corr(f"Étudiants L{idx}: filière illisible '{r.get('Filière')}' → {cible} (déduite du groupe {grp})")
            fil = cible
            stats["corrigees"] += 1
        else:
            motif_ligne.append(f"filière inconnue ({fil or 'vide'}) sans groupe probant ({grp or 'vide'})")
    if email and "@" not in email:
        email = ""
    if not email:
        email = f"{mat.lower()}@etu.ensiasd.uiz.ac.ma"
        enregistrer_corr(f"Étudiants L{idx}: email manquant → email institutionnel généré")
        stats["corrigees"] += 1
    if not tel:
        enregistrer_corr(f"Étudiants L{idx}: téléphone manquant → laissé vide")
        stats["corrigees"] += 1
    if not nais:
        motif_ligne.append("date de naissance manquante ou non interprétable")
    if fil not in CODES_FILIERES:
        motif_ligne.append(f"filière inconnue ({fil or 'vide'})")
    if not mat:
        motif_ligne.append("matricule manquant")
    if mat in seen_mat:
        motif_ligne.append(f"doublon de matricule {mat} (déjà vu ligne {seen_mat[mat]})")
    else:
        seen_mat[mat] = idx
    if motif_ligne:
        rej_rows.append([idx, mat, nom, prenom, "; ".join(motif_ligne)])
        report["rejets"].append(f"Étudiants L{idx}: {'; '.join(motif_ligne)}")
        stats["rejetees"] += 1
        continue
    if raw_email and "@etu.ensiasd.ac.ma" in raw_email and "@etu.ensiasd.uiz.ac.ma" in email:
        enregistrer("Etudiants.xlsx", idx, "Email", raw_email,
                    "domaine officiel @etu.ensiasd.uiz.ac.ma (A-01)", "CORRIGE",
                    "le système source porte l'ancien domaine")
    clean_rows.append([mat, nom, prenom, email, tel, nais, ville, fil, grp])
    stats["lignes"] += 1
write_csv(CLEAN / "etudiants.csv", ["matricule", "nom", "prenom", "email", "telephone", "date_naissance", "ville", "filiere", "groupe"], clean_rows)
write_csv(REJECT / "etudiants_rejetes.csv", ["ligne_brut", "matricule", "nom", "prenom", "motif"], rej_rows)
report["fichiers"][f].update(stats)

# ================================================================ 2. PROFESSEURS
f = "Professeurs.xlsx"
header, rows = read_sheet(f)
profile_file(f, header, rows)
clean_rows, rej_rows = [], []
seen_mat = {}
CODES_MODULES = {"MGS-101", "MGS-102", "MGS-103", "MGS-104", "MGS-105", "MGS-106",
                 "SDB-201", "SDB-202", "SDB-203", "SDB-204", "SDB-205", "SDB-206"}
stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
for idx, r in enumerate(rows, start=1):
    motif_ligne = []
    mat = norm_text(r.get("Matricule"))
    nom = norm_case_name(r.get("Nom"))
    prenom = norm_case_name(r.get("Prénom"))
    raw_email = norm_text(r.get("Email")).lower()
    email = norm_email(r.get("Email"))
    tel = norm_phone(r.get("Téléphone"))
    grade = norm_text(r.get("Grade")).upper()
    mods_brut = norm_text(r.get("Modules enseignés"))
    mods = [norm_text(m).upper() for m in mods_brut.split(",") if norm_text(m)] if mods_brut else []
    mods_valides = []
    for m in mods:
        if m in CODES_MODULES:
            mods_valides.append(m)
        else:
            m2 = re.sub(r"\s+", "", m).upper()
            if m2 in CODES_MODULES:
                mods_valides.append(m2)
                enregistrer_corr(f"Professeurs L{idx}: module '{m}' normalisé en {m2}")
                stats["corrigees"] += 1
            else:
                enregistrer_corr(f"Professeurs L{idx}: module inconnu '{m}' ignoré")
                stats["corrigees"] += 1
    grade_val = GRADE_MAP.get(grade, "vacataire")
    if grade and grade not in GRADE_MAP:
        enregistrer_corr(f"Professeurs L{idx}: grade '{grade}' non reconnu → vacataire")
        stats["corrigees"] += 1
    if not mat:
        motif_ligne.append("matricule manquant")
    if mat in seen_mat:
        motif_ligne.append(f"doublon de matricule {mat} (déjà vu ligne {seen_mat[mat]})")
    else:
        seen_mat[mat] = idx
    if not mods_valides:
        motif_ligne.append("aucun module valide enseigné")
    if motif_ligne:
        rej_rows.append([idx, mat, nom, prenom, "; ".join(motif_ligne)])
        report["rejets"].append(f"Professeurs L{idx}: {'; '.join(motif_ligne)}")
        stats["rejetees"] += 1
        continue
    clean_rows.append([mat, nom, prenom, email, tel, grade_val, "|".join(mods_valides)])
    stats["lignes"] += 1
write_csv(CLEAN / "professeurs.csv", ["matricule", "nom", "prenom", "email", "telephone", "grade", "modules"], clean_rows)
write_csv(REJECT / "professeurs_rejetes.csv", ["ligne_brut", "matricule", "nom", "prenom", "motif"], rej_rows)
report["fichiers"][f].update(stats)

# ================================================================ 3. MODULES & FILIÈRES
f = "Modules_Filieres.xlsx"
header, rows = read_sheet(f)
profile_file(f, header, rows)
clean_mods, clean_fils, rej_rows = [], [], {"modules": [], "filieres": []}
fil_seen = {}
stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
for idx, r in enumerate(rows, start=1):
    code_mod = norm_text(r.get("Code module")).upper()
    nom_mod = norm_case_name(r.get("Nom module"))
    code_fil = norm_text(r.get("Code filière")).upper()
    nom_fil = norm_text(r.get("Nom filière"))
    niveau = norm_text(r.get("Niveau"))
    annee = norm_text(r.get("Année universitaire")).replace("/", "-")
    coef = r.get("Coefficient")
    vol = r.get("Volume horaire")
    if code_fil not in CODES_FILIERES:
        rej_rows["modules"].append([idx, code_mod, nom_mod, f"code filière inconnu ({code_fil})"])
        report["rejets"].append(f"Modules_Filieres L{idx}: module {code_mod} rejeté (filière inconnue {code_fil})")
        stats["rejetees"] += 1
        continue
    if code_fil not in fil_seen:
        fil_seen[code_fil] = {"nom": nom_fil, "niveau": niveau, "annee": annee}
    else:
        # normalisation de la nomenclature : on retient la première désignation complète
        if len(nom_fil) > len(fil_seen[code_fil]["nom"]):
            enregistrer_corr(f"Modules_Filieres L{idx}: nom filière '{nom_fil}' harmonisé avec '{fil_seen[code_fil]['nom']}'")
            stats["corrigees"] += 1
    if coef is None:
        coef = 1
        enregistrer_corr(f"Modules_Filieres L{idx}: coefficient manquant → défaut 1")
        stats["corrigees"] += 1
    clean_mods.append([code_mod, nom_mod, code_fil, int(coef), int(vol or 24)])
    stats["lignes"] += 1
for code, info in fil_seen.items():
    clean_fils.append([code, info["nom"], info["niveau"], info["annee"]])
write_csv(CLEAN / "modules.csv", ["code", "nom", "filiere", "coefficient", "volume_horaire"], clean_mods)
write_csv(CLEAN / "filieres.csv", ["code", "nom", "niveau", "annee"], clean_fils)
write_csv(REJECT / "modules_rejetes.csv", ["ligne_brut", "code", "nom", "motif"], rej_rows["modules"])
report["fichiers"][f].update(stats)

# ================================================================ 4. HORAIRES
f = "Horaires_Enseignement.xlsx"
header, rows = read_sheet(f)
profile_file(f, header, rows)
clean_rows, rej_rows = [], []
import csv as _csv

with open(CLEAN / "professeurs.csv", encoding="utf-8-sig") as fh:
    prof_valides = {row[0] for row in _csv.reader(fh) if row} - {"matricule"}
with open(CLEAN / "modules.csv", encoding="utf-8-sig") as fh:
    mod_valides = {row[0] for row in _csv.reader(fh) if row} - {"code"}
stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
seen_slots = []
for idx, r in enumerate(rows, start=1):
    motif = []
    jour = norm_text(r.get("Jour")).lower()
    hdeb = norm_heure(r.get("Heure début"))
    hfin = norm_heure(r.get("Heure fin"))
    mod = norm_text(r.get("Module")).upper()
    fil = norm_text(r.get("Filière")).upper()
    prof = norm_text(r.get("Professeur"))
    salle = norm_text(r.get("Salle"))
    typ = norm_text(r.get("Type")).lower()
    if jour not in JOURS:
        motif.append(f"jour invalide ({jour})")
    if hdeb is None or hfin is None:
        motif.append("heures non interprétables")
    elif hfin <= hdeb:
        motif.append(f"heure fin ({hfin}) <= début ({hdeb})")
    if mod not in mod_valides:
        motif.append(f"module inconnu ({mod})")
    if fil not in CODES_FILIERES:
        motif.append(f"filière inconnue ({fil})")
    if prof not in prof_valides:
        motif.append(f"professeur inexistant ({prof})")
    if not motif and any(s[0] == jour and s[1] == prof and s[2] < hfin and hdeb < s[3] for s in seen_slots):
        motif.append("conflit d'emploi du temps (prof déjà occupé)")
    if not motif:
        seen_slots.append((jour, prof, hdeb, hfin))
    if motif:
        rej_rows.append([idx, jour, mod, prof, "; ".join(motif)])
        report["rejets"].append(f"Horaires L{idx}: {'; '.join(motif)}")
        stats["rejetees"] += 1
        continue
    clean_rows.append([jour, hdeb, hfin, mod, fil, prof, salle, typ])
    stats["lignes"] += 1
write_csv(CLEAN / "seances.csv", ["jour", "heure_debut", "heure_fin", "module", "filiere", "professeur", "salle", "type"], clean_rows)
write_csv(REJECT / "horaires_rejetes.csv", ["ligne_brut", "jour", "module", "professeur", "motif"], rej_rows)
report["fichiers"][f].update(stats)

# ================================================================ 5/6. CONTRÔLES & EXAMENS
# RG-10 appliquée aussi au nettoyage : aucun professeur (responsable ou surveillant)
# ne peut être affecté à deux évaluations qui se chevauchent le même jour.
evals_nettoyees = []  # (fichier, ref, date, hdeb, hfin, profs_impliques)
for f, out in (("Calendrier_Controles.xlsx", "controles"), ("Calendrier_Examens.xlsx", "examens")):
    header, rows = read_sheet(f)
    profile_file(f, header, rows)
    clean_rows, rej_rows = [], []
    seen_refs = set()
    stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
    for idx, r in enumerate(rows, start=1):
        motif = []
        ref = norm_text(r.get("Référence"))
        mod = norm_text(r.get("Module")).upper()
        fil = norm_text(r.get("Filière")).upper()
        d = norm_date(r.get("Date"))
        hdeb = norm_heure(r.get("Heure début"))
        duree = r.get("Durée (h)")
        prof = norm_text(r.get("Professeur responsable"))
        s1 = norm_text(r.get("Surveillant 1"))
        s2 = norm_text(r.get("Surveillant 2"))
        salle = norm_text(r.get("Salle"))
        if ref in seen_refs:
            motif.append(f"référence dupliquée ({ref})")
        else:
            seen_refs.add(ref)
        if mod not in mod_valides:
            motif.append(f"module inconnu ({mod})")
        if fil not in CODES_FILIERES:
            motif.append(f"filière inconnue ({fil})")
        if not d:
            motif.append("date non interprétable")
        if hdeb is None:
            motif.append("heure début non interprétable")
        if prof and prof not in prof_valides:
            motif.append(f"professeur responsable inexistant ({prof})")
        if not prof:
            motif.append("professeur responsable manquant")
        surveillants = []
        for s in (s1, s2):
            if not s:
                continue
            if s in prof_valides:
                surveillants.append(s)
            else:
                enregistrer_corr(f"{out} L{idx}: surveillant inconnu '{s}' ignoré")
                stats["corrigees"] += 1
        if not motif:
            hfin = hdeb + (norm_heure(duree) or 1.5)
            impliques = set(surveillants) | {prof}
            for (_f_autre, ref_autre, d_autre, h2, f2, impl_autres) in evals_nettoyees:
                if d_autre == d and h2 < hfin and hdeb < f2 and (impliques & impl_autres):
                    communs = impliques & impl_autres
                    motif.append(
                        f"conflit de surveillance RG-10 ({', '.join(communs)} déjà sur {ref_autre} le {d} à {h2}h)")
                    break
        if motif:
            rej_rows.append([idx, ref, mod, "; ".join(motif)])
            report["rejets"].append(f"{out} L{idx}: {'; '.join(motif)}")
            stats["rejetees"] += 1
            continue
        duree_val = norm_heure(duree) or 1.5
        evals_nettoyees.append((out, ref, d, hdeb, hdeb + duree_val, set(surveillants) | {prof}))
        clean_rows.append([ref, mod, fil, d, hdeb, duree_val, prof, "|".join(surveillants), salle])
        stats["lignes"] += 1
    write_csv(CLEAN / f"{out}.csv", ["reference", "module", "filiere", "date", "heure_debut", "duree", "professeur", "surveillants", "salle"], clean_rows)
    write_csv(REJECT / f"{out}_rejetes.csv", ["ligne_brut", "reference", "module", "motif"], rej_rows)
    report["fichiers"][f].update(stats)

# ================================================================ 7. NOTES
f = "Notes.xlsx"
header, rows = read_sheet(f)
profile_file(f, header, rows)
import csv as _csv

etu_valides, etu_filiere = set(), {}
with open(CLEAN / "etudiants.csv", encoding="utf-8-sig") as fh:
    for row in _csv.reader(fh):
        if row and row[0] != "matricule":
            etu_valides.add(row[0])
            etu_filiere[row[0]] = row[7]
mod_filiere = {}
with open(CLEAN / "modules.csv", encoding="utf-8-sig") as fh:
    for row in _csv.reader(fh):
        if row and row[0] != "code":
            mod_filiere[row[0]] = row[2]
clean_rows, rej_rows = [], []
seen_note = set()
stats = {"lignes": 0, "corrigees": 0, "rejetees": 0}
for idx, r in enumerate(rows, start=1):
    motif = []
    etu = norm_text(r.get("Matricule étudiant"))
    mod = norm_text(r.get("Code module")).upper()
    typ = norm_text(r.get("Type")).lower()
    val = r.get("Note")
    typ_map = {"contrôle": "controle", "examen": "examen"}
    typ_val = typ_map.get(typ)
    if etu not in etu_valides:
        motif.append(f"étudiant inexistant ({etu})")
    if mod not in mod_valides:
        motif.append(f"module inexistant ({mod})")
    elif etu in etu_filiere and mod in mod_filiere and etu_filiere[etu] != mod_filiere[mod]:
        motif.append(f"incohérence filière ({etu} en {etu_filiere[etu]}, module {mod} en {mod_filiere[mod]})")
    if typ_val is None:
        motif.append(f"type invalide ({typ})")
    absent = 0
    if isinstance(val, str) and norm_text(val).upper() == "AB":
        absent = 1  # décision V2 : l'absence est signalée, elle ne vaut pas zéro
        enregistrer(f, idx, "Note", "AB",
                    "conservée avec absent=1, valeur 0", "CORRIGE",
                    "hypothèse du projet : l'absence ne vaut pas zéro")
        val = 0
    if val is None or norm_text(val) == "":
        if not motif:
            motif.append("note manquante")
    else:
        try:
            valf = float(str(val).replace(",", "."))
        except ValueError:
            motif.append(f"note non numérique ({val})")
            valf = None
        if valf is not None and not (0 <= valf <= 20):
            motif.append(f"note hors bornes ({valf})")
            valf = None
        if valf is None and "note" not in "; ".join(motif):
            pass
    if motif:
        rej_rows.append([idx, etu, mod, typ, "; ".join(motif)])
        report["rejets"].append(f"Notes L{idx}: {'; '.join(motif)}")
        stats["rejetees"] += 1
        continue
    cle = (etu, mod, typ_val)
    if cle in seen_note:
        rej_rows.append([idx, etu, mod, typ_val, "note dupliquée (même étudiant/module/type)"])
        report["rejets"].append(f"Notes L{idx}: doublon note {etu}/{mod}/{typ_val}")
        stats["rejetees"] += 1
        continue
    seen_note.add(cle)
    clean_rows.append([etu, mod, typ_val, round(float(str(val).replace(',', '.')), 2), absent])
    stats["lignes"] += 1
write_csv(CLEAN / "notes.csv", ["etudiant", "module", "type", "valeur", "absent"], clean_rows)
write_csv(REJECT / "notes_rejetes.csv", ["ligne_brut", "etudiant", "module", "type", "motif"], rej_rows)
report["fichiers"][f].update(stats)

report["resume"] = {
    "total_corrections": len(report["corrections"]),
    "total_rejets": len(report["rejets"]),
    "notes_finales": "Non importées depuis Excel : calculées dans Odoo par la règle 40/60 configurable (RG, voir DECISIONS.md D-05).",
}
# tout rejet du journal est tracé dans le registre (exhaustivité)
fichier_section = None
for j in report["rejets"]:
    m2 = re.match(r"([A-Za-zÀ-ſ_]+) L(\d+): (.*)", j)
    if m2:
        enregistrer(m2.group(1), int(m2.group(2)), "ligne", None, "rejetée", "REJETE", m2.group(3))

# domaine mail officiel (A-01) : chaque email source @ensiasd.ac.ma / @etu.ensiasd.ac.ma corrigé est déjà tracé dans la boucle Étudiants
n_domaine = sum(1 for d in registre if d.get("colonne") == "Email" and d.get("statut_final") == "CORRIGE")
report["resume"]["corrections_domaine_mail"] = n_domaine
json_write(REPORTS / "cleaning_report_v2.json", report)
# déduplication : une même (fichier, ligne, décision) ne peut figurer deux fois
vus_reg = set()
registre_unique = []
for d in registre:
    cle = (d["fichier"], d["ligne"], d["decision"])
    if cle not in vus_reg:
        vus_reg.add(cle)
        registre_unique.append(d)
registre = registre_unique

json_write(REPORTS / "registre_reconciliation_v2.json", {
    "version": "2",
    "description": "Registre de réconciliation exhaustif : chaque cellule corrigée "
                   "ou ligne rejetée des 7 fichiers sources data/v2.",
    "total_decisions": len(registre),
    "decisions": registre,
})
print("=== RÉSUMÉ DU NETTOYAGE ===")
for f, s in report["fichiers"].items():
    print(f"{f}: {s.get('lignes', 0)} importées, {s.get('corrigees', 0)} corrigées, {s.get('rejetees', 0)} rejetées")
print(f"Total : {report['resume']['total_corrections']} corrections, {report['resume']['total_rejets']} rejets")
