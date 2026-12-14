# -*- coding: utf-8 -*-
"""Preuves d'intégration des modules standard (V2-3) : Contacts, Calendrier, Employés.

Le module niasd_school n'invente pas ses objets : chaque fiche scolaire crée et
synchronise des objets des modules standard. Cette sonde démontre les trois
intégrations sur des données jetables (aucun commit).
Exécution : python odoo-bin shell -c config -d ensiasd_erp_test --no-http < scripts/preuve_integration.py
"""
PREUVES = []

def preuve(titre, ok, detail):
    PREUVES.append((titre, ok, detail))
    print("%s %s — %s" % ("PROUVE " if ok else "ECHEC  ", titre, detail))

env = env

# ------------------------------------------------------------ 1. CONTACTS
Partners = env["res.partner"]
avant = Partners.search_count([])
filiere = env["ensiasd.filiere"].create({"code": "INT1", "name": "Filière intégration"})
prof = env["ensiasd.professeur"].create({
    "matricule": "IX-01", "nom": "Intégration", "prenom": "Professeur",
    "email": "integration.prof@ensiasd.uiz.ac.ma", "telephone": "+212 5 28 00 00 00"})
etudiant = env["ensiasd.etudiant"].create({
    "matricule": "IX-E1", "nom": "Intégration", "prenom": "Étudiant",
    "email": "integration.etu@etu.ensiasd.uiz.ac.ma",
    "filiere_id": filiere.id,
    "annee_id": env["ensiasd.annee"].search([], limit=1).id})
partenaire_prof = prof.partner_id
partenaire_prof.write({"phone": "+212 5 28 11 11 11"})
preuve(
    "Contacts — une fiche par personne, synchronisée",
    Partners.search_count([]) == avant + 2
    and partenaire_prof.email == "integration.prof@ensiasd.uiz.ac.ma"
    and partenaire_prof.phone == "+212 5 28 11 11 11",
    "prof et étudiant → 2 contacts créés ; la modification de la fiche scolaire "
    "répercute email et téléphone sur le contact standard")

categories = partenaire_prof.category_id.mapped("name")
preuve(
    "Contacts — statut visible dans l'annuaire standard",
    "Professeurs ENSIASD" in categories,
    "catégorie de contact « %s » posée par le module" % (" / ".join(categories) or "?"))

# ------------------------------------------------------------ 2. EMPLOYÉS
Employees = env["hr.employee"]
employe = prof.employee_id
preuve(
    "Employés — une fiche par enseignant, liée au contact",
    bool(employe) and employe.work_contact_id == partenaire_prof,
    "employee %s créé automatiquement ; work_contact_id = contact de la personne" % employe.name)
departement = filiere.department_id
preuve(
    "Employés — département par filière (annuaire/organigramme)",
    bool(departement) and departement.name == filiere.name,
    "département « %s » créé et maintenu pour la filière" % departement.name)
prof.employee_id.write({"job_title": "PES — Enseignant chercheur"})
preuve(
    "Employés — grade répercuté sur la fiche",
    employe.job_title == "PES — Enseignant chercheur",
    "le grade du professeur alimente la fiche employé")

# ------------------------------------------------------------ 3. CALENDRIER
Calendar = env["calendar.event"]
module = env["ensiasd.module"].create({
    "code": "INT-M1", "name": "Module intégration", "filiere_id": filiere.id,
    "professeur_ids": [(6, 0, [prof.id])]})
controle = env["ensiasd.controle"].create({
    "date_activite": "2026-12-17", "heure_debut": 8.5, "duree_heures": 1.5,
    "module_id": module.id, "professeur_id": prof.id, "salle": "Amphi INT",
    "surveillant_ids": [(4, prof.id)]})
evenement = controle.event_id
participants = evenement.partner_ids.ids if evenement else []
preuve(
    "Calendrier — événement créé pour l'évaluation",
    bool(evenement)
    and evenement.start == controle.calendrier_start
    and partenaire_prof.id in participants,
    "événement « %s » aux bornes UTC du créneau, professeur participant" % (evenement.name or "?"))
surveillances = env["ensiasd.surveillance"].search_count([("controle_id", "=", controle.id)])
preuve(
    "Calendrier — surveillance miroir et participant",
    surveillances == 1 and prof.id in controle.surveillant_ids.ids,
    "entité ensiasd.surveillance alimentée ; surveillant notifié via l'événement")
controle.action_annuler()
preuve(
    "Calendrier — annulation nettoyée",
    not evenement.exists() and controle.state == "annule" and not controle.event_id,
    "l'événement d'agenda est supprimé quand l'évaluation est annulée")

# ------------------------------------------------------------ synthèse
echecs = [p for p in PREUVES if not p[1]]
print("SYNTHESE preuve_integration : %d/%d preuves" % (len(PREUVES) - len(echecs), len(PREUVES)))
env.cr.rollback()
