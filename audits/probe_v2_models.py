# -*- coding: utf-8 -*-
"""Sonde V2 : valide les comportements métier corrigés sur la base de test.

Exécution : python odoo-bin shell -c config -d ensiasd_erp_test < audits/probe_v2_models.py
Aucun commit : tout est annulé à la sortie du shell (rollback final).
Chaque échec attendu est isolé dans un savepoint : la création partielle qui a
déclenché l'erreur est annulée et ne pollue pas la transaction.
"""
PASS = FAIL = 0

def check(label, fn):
    global PASS, FAIL
    try:
        fn()
        PASS += 1
        print("PASS %s" % label)
    except AssertionError as e:
        FAIL += 1
        print("FAIL %s : %s" % (label, e))
    except Exception as e:  # noqa: BLE001
        FAIL += 1
        print("FAIL %s : %s %s" % (label, type(e).__name__, str(e)[:180]))

def attendu(label, exc):
    raise AssertionError("%s levé : %s" % (label, exc))

def veut_echec(label, fn, morceaux):
    if isinstance(morceaux, str):
        morceaux = (morceaux,)
    try:
        with env.cr.savepoint():
            fn()
    except Exception as e:  # noqa: BLE001
        if any(m in str(e) for m in morceaux):
            return
        attendu("erreur inattendue (%s attendu)" % "/".join(morceaux), e)
    attendu("aucune erreur levée (attendu : %s)" % "/".join(morceaux), "")

env = env  # fourni par le shell Odoo

# ------------------------------------------------------------ jeu de données
Annee, Filiere, Module = env["ensiasd.annee"], env["ensiasd.filiere"], env["ensiasd.module"]
Prof, Etu, Seance = env["ensiasd.professeur"], env["ensiasd.etudiant"], env["ensiasd.seance"]
Ctrl, Exam, Note = env["ensiasd.controle"], env["ensiasd.examen"], env["ensiasd.note"]

annee = Annee.search([], limit=1)
prof1 = Prof.create({"matricule": "PT-01", "nom": "Test", "prenom": "Alice", "grade": "pa"})
prof2 = Prof.create({"matricule": "PT-02", "nom": "Test", "prenom": "Brahim"})
filiere = Filiere.create({"code": "TFIL", "name": "Filière de test", "annee_id": annee.id})
mod1 = Module.create({"code": "TMD1", "name": "Module 1", "filiere_id": filiere.id,
                      "professeur_ids": [(6, 0, [prof1.id, prof2.id])]})
mod2 = Module.create({"code": "TMD2", "name": "Module 2", "filiere_id": filiere.id,
                      "professeur_ids": [(6, 0, [prof1.id])]})
mod3 = Module.create({"code": "TMD3", "name": "Module 3", "filiere_id": filiere.id,
                      "professeur_ids": [(6, 0, [prof2.id])]})

# ------------------------------------------------------------ RG-16 / RG-17
check("RG-16 : séance confiée à un professeur hors module refusée",
      lambda: veut_echec("RG-16",
          lambda: Seance.create({"date_activite": "2026-12-14", "heure_debut": 8.5, "heure_fin": 10.5,
                                 "module_id": mod3.id, "professeur_id": prof1.id, "salle": "A1"}),
          "RG-16"))
check("RG-17 : séance hors période académique refusée",
      lambda: veut_echec("RG-17",
          lambda: Seance.create({"date_activite": "2030-01-05", "heure_debut": 8.5, "heure_fin": 10.5,
                                 "module_id": mod1.id, "professeur_id": prof1.id, "salle": "A1"}),
          "RG-17"))

# ------------------------------------------------------------ séances + RG-09
S1 = Seance.create({"date_activite": "2026-12-14", "heure_debut": 10.5, "heure_fin": 12.5,
                    "module_id": mod1.id, "professeur_id": prof1.id, "salle": "A1"})
print("INFO séance S1 :", S1.name, "| calendrier", S1.calendrier_start, "→", S1.calendrier_stop)

check("RG-09 : même salle qui se chevauche refusée",
      lambda: veut_echec("RG-09",
          lambda: Seance.create({"date_activite": "2026-12-14", "heure_debut": 9.5, "heure_fin": 11.5,
                                 "module_id": mod1.id, "professeur_id": prof1.id, "salle": "A1"}),
          "RG-09"))
S2 = Seance.create({"date_activite": "2026-12-14", "heure_debut": 8.0, "heure_fin": 10.5,
                    "module_id": mod1.id, "professeur_id": prof2.id, "salle": "A1"})
check("RG-09 : même professeur sur deux séances qui se chevauchent refusé",
      lambda: veut_echec("RG-09",
          lambda: Seance.create({"date_activite": "2026-12-14", "heure_debut": 9.0, "heure_fin": 11.0,
                                 "module_id": mod2.id, "professeur_id": prof1.id, "salle": "B2"}),
          "RG-09"))
check("RG-09 : conflit détecté aussi à la MODIFICATION",
      lambda: veut_echec("RG-09", lambda: S2.write({"heure_debut": 11.0, "heure_fin": 13.0}), "RG-09"))
check("RG-11 : fin antérieure au début refusée",
      lambda: veut_echec("RG-11",
          lambda: Seance.create({"date_activite": "2026-12-14", "heure_debut": 10.0, "heure_fin": 9.0,
                                 "module_id": mod1.id, "professeur_id": prof2.id, "salle": "C3"}),
          "check constraint"))

# ------------------------------------------------------------ évaluations + RG-20 / RG-10
check("RG-20 : salle partagée séance/évaluation refusée",
      lambda: veut_echec("RG-20",
          lambda: Ctrl.create({"name": "CTRL-TEST-1", "date_activite": "2026-12-14", "heure_debut": 11.0,
                               "duree_heures": 1.0, "module_id": mod1.id, "professeur_id": prof2.id,
                               "salle": "A1"}),
          "RG-20"))
C1 = Ctrl.create({"name": "CTRL-TEST-1", "date_activite": "2026-12-11", "heure_debut": 8.0,
                  "duree_heures": 1.5, "module_id": mod1.id, "professeur_id": prof1.id, "salle": "S-EVAL"})
check("Calendrier : l'évaluation génère un événement partagé", lambda: (
    None if (C1.event_id and set(C1.event_id.partner_ids.ids) & {prof1.partner_id.id})
    else attendu("événement absent", "event_id=%s" % C1.event_id.id)))
C1.surveillant_ids = [(4, prof2.id)]
check("Surveillance : miroir créé automatiquement", lambda: (
    None if env["ensiasd.surveillance"].search_count([("controle_id", "=", C1.id)]) == 1
    else attendu("miroir manquant", "")))
check("RG-10 : surveillant occupé par son propre cours refusé",
      lambda: veut_echec("RG-10",
          lambda: Ctrl.create({"name": "CTRL-TEST-2", "date_activite": "2026-12-14", "heure_debut": 11.0,
                               "duree_heures": 1.0, "module_id": mod1.id, "professeur_id": prof2.id,
                               "salle": "S2", "surveillant_ids": [(4, prof1.id)]}),
          "RG-10"))
E2 = Ctrl.create({"name": "CTRL-TEST-3", "date_activite": "2026-12-11", "heure_debut": 10.0,
                  "duree_heures": 1.0, "module_id": mod2.id, "professeur_id": prof1.id,
                  "salle": "S3", "surveillant_ids": [(4, prof2.id)]})
check("RG-10 : un même surveillant sur deux évaluations simultanées refusé",
      lambda: veut_echec("RG-10",
          lambda: Ctrl.create({"name": "CTRL-TEST-5", "date_activite": "2026-12-11", "heure_debut": 10.25,
                               "duree_heures": 0.5, "module_id": mod2.id, "professeur_id": prof1.id,
                               "salle": "S5", "surveillant_ids": [(4, prof2.id)]}),
          "RG-10"))
EVENT = C1.event_id
C1.action_annuler()
check("Annulation : état annulé + événement supprimé + surveillance retirée", lambda: (
    None if (C1.state == "annule" and not C1.event_id and not EVENT.exists()
             and not env["ensiasd.surveillance"].search_count([("controle_id", "=", C1.id)]))
    else attendu("nettoyage incomplet",
                 "state=%s event=%s evt_existe=%s surv=%s" % (
                     C1.state, C1.event_id.id, EVENT.exists(),
                     env["ensiasd.surveillance"].search_count([("controle_id", "=", C1.id)])))))
C2 = Ctrl.create({"name": "CTRL-TEST-4", "date_activite": "2026-12-11", "heure_debut": 8.0,
                  "duree_heures": 1.5, "module_id": mod1.id, "professeur_id": prof1.id,
                  "salle": "S-EVAL"})
check("Annulation : évaluation annulée ne bloque plus le planning",
      lambda: None if C2.state == "planifie" else attendu("état", C2.state))

# ------------------------------------------------------------ notes : RG-18 / RG-19 / absence
etu = Etu.create({"matricule": "ET-99", "nom": "Test", "prenom": "Cyrille",
                  "filiere_id": filiere.id, "annee_id": annee.id})
check("RG-18 : note sur une évaluation à venir refusée",
      lambda: veut_echec("RG-18",
          lambda: Note.create({"etudiant_id": etu.id, "module_id": mod1.id, "type": "examen",
                               "valeur": 12.0}),
          "RG-18"))
NC = Note.create({"etudiant_id": etu.id, "module_id": mod1.id, "type": "controle", "valeur": 12.0})
check("RG-18 : lien automatique note → contrôle", lambda: (
    None if NC.controle_id == C2 else attendu("mauvais lien", "controle_id=%s" % NC.controle_id.name)))
EX1 = Exam.create({"name": "EX-TEST-1", "date_activite": "2026-12-11", "heure_debut": 13.0,
                   "duree_heures": 2.0, "module_id": mod1.id, "professeur_id": prof1.id,
                   "salle": "S-EX"})
NE = Note.create({"etudiant_id": etu.id, "module_id": mod1.id, "type": "examen", "valeur": 14.0})
check("RG-18 : lien automatique note → examen", lambda: (
    None if NE.examen_id == EX1 else attendu("mauvais lien", "examen_id=%s" % NE.examen_id.name)))

import odoo.api
admin = env["res.users"].search([("login", "=", "admin")], limit=1)
E_admin = odoo.api.Environment(env.cr, admin.id, {})
check("RG-19 : création manuelle d'une note finale refusée (même pour l'admin)",
      lambda: veut_echec("RG-19",
          lambda: E_admin["ensiasd.note"].create({"etudiant_id": etu.id, "module_id": mod1.id,
                                                  "type": "finale", "valeur": 15.0}),
          "RG-19"))
Note.calculer_notes_finales(module_id=mod1.id)
NFin = Note.search([("etudiant_id", "=", etu.id), ("module_id", "=", mod1.id), ("type", "=", "finale")])
check("Calcul : finale = 40 % contrôle + 60 % examen", lambda: (
    None if len(NFin) == 1 and abs(NFin.valeur - round(0.4 * 12 + 0.6 * 14, 2)) < 0.005
    else attendu("valeur", "%s != %s" % (NFin.valeur, round(0.4 * 12 + 0.6 * 14, 2)))))
check("RG-19 : modification manuelle d'une finale refusée (admin)",
      lambda: veut_echec("RG-19",
          lambda: E_admin["ensiasd.note"].browse(NFin.id).write({"valeur": 18.0}),
          "RG-19"))

# absence : examen en AB → pas de finale, calcul ignoré
etu2 = Etu.create({"matricule": "ET-98", "nom": "Test", "prenom": "Dalia",
                   "filiere_id": filiere.id, "annee_id": annee.id})
Note.create({"etudiant_id": etu2.id, "module_id": mod1.id, "type": "controle", "valeur": 10.0})
Note.create({"etudiant_id": etu2.id, "module_id": mod1.id, "type": "examen", "valeur": 0.0,
             "absent": True})
Note.calculer_notes_finales(module_id=mod1.id)
check("Absence : examen AB → aucune finale calculée",
      lambda: None if not Note.search([("etudiant_id", "=", etu2.id), ("type", "=", "finale")])
      else attendu("finale créée", ""))

check("RG-15 : doublon de note refusé",
      lambda: veut_echec("RG-15",
          lambda: Note.create({"etudiant_id": etu.id, "module_id": mod1.id, "type": "controle",
                               "valeur": 9.0}),
          "check_note_uniq"))

# ------------------------------------------------------------ RG-05 côté serveur
prof1.action_creer_compte()
E_prof = odoo.api.Environment(env.cr, prof1.user_id.id, {})
check("RG-05 : note hors modules du professeur refusée",
      lambda: veut_echec("RG-05",
          lambda: E_prof["ensiasd.note"].create({"etudiant_id": etu.id, "module_id": mod3.id,
                                                 "type": "controle", "valeur": 10.0}),
          ("RG-05", "top secrets")))
Ctrl.create({"name": "CTRL-TMD2", "date_activite": "2026-12-12", "heure_debut": 9.0,
             "duree_heures": 1.0, "module_id": mod2.id, "professeur_id": prof1.id, "salle": "S-T2"})
note_prof = E_prof["ensiasd.note"].create({"etudiant_id": etu.id, "module_id": mod2.id,
                                           "type": "controle", "valeur": 11.0})
check("RG-05 : le professeur peut créer une note de son module (A-13 corrigé)",
      lambda: None if note_prof.valeur == 11.0 else attendu("valeur", str(note_prof.valeur)))

# ------------------------------------------------------------ identité & portail
check("Contacts : une seule fiche contact pour la personne", lambda: (
    None if env["res.partner"].search_count([("name", "=", "Test Alice")]) == 1
    else attendu("partenaires doublons",
                 str(env["res.partner"].search_count([("name", "=", "Test Alice")])))))
check("Employés : fiche liée au contact (un seul contact pour la personne)", lambda: (
    None if prof1.employee_id.work_contact_id == prof1.partner_id
    else attendu("work_contact", str(prof1.employee_id.work_contact_id))))
etu.action_creer_compte()
check("Portail : le compte étudiant est un utilisateur portal (A-11)", lambda: (
    None if (etu.user_id and etu.user_id.has_group("base.group_portal")
             and not etu.user_id.has_group("base.group_user"))
    else attendu("groupes", "portal=%s internal=%s" % (
        etu.user_id.has_group("base.group_portal"), etu.user_id.has_group("base.group_user")))))

# ------------------------------------------------------------ synthèse
print("SYNTHESE probe_v2_models : %d PASS, %d FAIL" % (PASS, FAIL))
env.cr.rollback()
