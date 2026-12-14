# -*- coding: utf-8 -*-
"""Tests V2 des règles de gestion — assertions réelles (messages RG et valeurs calculées).

Chaque test vérifie soit l'EXACT message RG attendu, soit une valeur calculée
exacte (formule 40/60, moyennes pondérées). Les jeux de données sont créés dans
la transaction du test et annulés à la fin (TransactionCase).
"""
from datetime import date, timedelta

from odoo import fields
from odoo.exceptions import AccessError, ValidationError, UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestReglesGestion(TransactionCase):

    def setUp(self):
        super().setUp()
        Env = self.env
        self.annee = Env["ensiasd.annee"].search([("name", "=", "2026-2027")], limit=1)
        self.filiere = Env["ensiasd.filiere"].create({
            "code": "TST", "name": "Filière tests", "annee_id": self.annee.id})
        self.prof_a = Env["ensiasd.professeur"].create({
            "matricule": "TT-01", "nom": "Prof", "prenom": "Alpha", "grade": "pa"})
        self.prof_b = Env["ensiasd.professeur"].create({
            "matricule": "TT-02", "nom": "Prof", "prenom": "Beta"})
        self.mod1 = Env["ensiasd.module"].create({
            "code": "TT-M1", "name": "Module tests 1", "filiere_id": self.filiere.id,
            "coefficient": 3, "professeur_ids": [(6, 0, [self.prof_a.id, self.prof_b.id])],
            "date_debut_cours": date(2026, 9, 14), "date_fin_cours": date(2027, 1, 22)})
        self.mod2 = Env["ensiasd.module"].create({
            "code": "TT-M2", "name": "Module tests 2", "filiere_id": self.filiere.id,
            "coefficient": 2, "professeur_ids": [(6, 0, [self.prof_a.id])],
            "date_debut_cours": date(2026, 9, 14), "date_fin_cours": date(2027, 1, 22)})
        self.etu = Env["ensiasd.etudiant"].create({
            "matricule": "TE-01", "nom": "Etu", "prenom": "Test",
            "filiere_id": self.filiere.id, "annee_id": self.annee.id})
        self.etu2 = Env["ensiasd.etudiant"].create({
            "matricule": "TE-02", "nom": "Etu", "prenom": "Second",
            "filiere_id": self.filiere.id, "annee_id": self.annee.id})
        # évaluations passées (saisie de notes autorisée, RG-18)
        self.ctrl1 = Env["ensiasd.controle"].create({
            "date_activite": "2026-12-11", "heure_debut": 8.0, "duree_heures": 1.5,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "S-T"})
        self.exam1 = Env["ensiasd.examen"].create({
            "date_activite": "2026-12-11", "heure_debut": 10.5, "duree_heures": 2.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_b.id, "salle": "S-X"})

    # ------------------------------------------------------------ emploi du temps
    def test_rg09_conflit_salle_a_la_creation_et_a_la_modification(self):
        self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SA"})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.seance"].create({
                "date_activite": "2026-12-15", "heure_debut": 9.0, "heure_fin": 11.0,
                "module_id": self.mod1.id, "professeur_id": self.prof_b.id, "salle": "SA"})
        self.assertIn("RG-09", str(ctx.exception),
                      "le conflit de salle doit citer RG-09")
        # séance durable (créée hors du bloc attrapé : Odoo 20 annule la
        # transaction du bloc assertRaises) pour éprouver la MODIFICATION
        tardive = self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 13.0, "heure_fin": 15.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_b.id, "salle": "SA"})
        with self.assertRaises(ValidationError) as ctx:
            tardive.write({"heure_debut": 9.5, "heure_fin": 11.5})
        self.assertIn("RG-09", str(ctx.exception),
                      "le conflit doit aussi être détecté à la modification")

    def test_rg09_creneaux_adjacents_autorises(self):
        # 8h30–10h30 puis 10h30–12h50 : bornes qui se touchent sans se recouvrir
        self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SA"})
        seconde = self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 10.5, "heure_fin": 12.833,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SA"})
        self.assertTrue(seconde.id, "un créneau adjacent doit être accepté")

    def test_rg09_professeur_double_reservation(self):
        self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 14.0, "heure_fin": 16.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SB"})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.seance"].create({
                "date_activite": "2026-12-15", "heure_debut": 15.0, "heure_fin": 17.0,
                "module_id": self.mod2.id, "professeur_id": self.prof_a.id, "salle": "SC"})
        self.assertIn("RG-09", str(ctx.exception))

    def test_rg11_fin_avant_debut(self):
        # rejet soit par le contrôle Python (RG-11), soit par la contrainte SQL
        with self.assertRaises(Exception) as ctx:
            self.env["ensiasd.seance"].create({
                "date_activite": "2026-12-15", "heure_debut": 10.0, "heure_fin": 9.0,
                "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SD"})
        self.assertTrue(
            "RG-11" in str(ctx.exception) or "check_periode_cours" in str(ctx.exception),
            "la fin antérieure au début doit être rejetée, message : %s" % ctx.exception)

    def test_rg16_professeur_hors_module_refuse(self):
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.seance"].create({
                "date_activite": "2026-12-16", "heure_debut": 8.5, "heure_fin": 10.5,
                "module_id": self.mod2.id, "professeur_id": self.prof_b.id, "salle": "SE"})
        self.assertIn("RG-16", str(ctx.exception),
                      "prof_b n'enseigne pas TT-M2 : la séance doit être refusée")

    def test_rg17_date_hors_periode_academique(self):
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.seance"].create({
                "date_activite": "2030-01-10", "heure_debut": 8.5, "heure_fin": 10.5,
                "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SF"})
        self.assertIn("RG-17", str(ctx.exception))

    def test_rg20_salle_partagee_entre_seance_et_evaluation(self):
        self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SG"})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.controle"].create({
                "date_activite": "2026-12-15", "heure_debut": 9.0, "duree_heures": 1.0,
                "module_id": self.mod1.id, "professeur_id": self.prof_b.id, "salle": "SG"})
        self.assertIn("RG-20", str(ctx.exception),
                      "salle occupée par une activité d'autre nature : RG-20")

    # ------------------------------------------------------------ surveillances
    def test_rg10_surveillant_pendant_son_propre_cours(self):
        self.env["ensiasd.seance"].create({
            "date_activite": "2026-12-15", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id, "salle": "SH"})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.controle"].create({
                "date_activite": "2026-12-15", "heure_debut": 9.0, "duree_heures": 1.0,
                "module_id": self.mod1.id, "professeur_id": self.prof_b.id,
                "salle": "SI", "surveillant_ids": [(4, self.prof_a.id)]})
        self.assertIn("RG-10", str(ctx.exception),
                      "surveiller pendant son propre enseignement doit être refusé")

    def test_rg10_meme_surveillant_sur_deux_evaluations_simultanees(self):
        self.env["ensiasd.controle"].create({
            "date_activite": "2026-12-15", "heure_debut": 10.0, "duree_heures": 1.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id,
            "salle": "SJ", "surveillant_ids": [(4, self.prof_b.id)]})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.controle"].create({
                "date_activite": "2026-12-15", "heure_debut": 10.5, "duree_heures": 1.0,
                "module_id": self.mod1.id, "professeur_id": self.prof_a.id,
                "salle": "SK", "surveillant_ids": [(4, self.prof_b.id)]})
        self.assertIn("RG-10", str(ctx.exception))

    def test_annulation_libere_le_creneau_et_nettoie_agenda_surveillances(self):
        controle = self.env["ensiasd.controle"].create({
            "date_activite": "2026-12-15", "heure_debut": 10.0, "duree_heures": 1.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_a.id,
            "salle": "SL", "surveillant_ids": [(4, self.prof_b.id)]})
        event = controle.event_id
        self.assertTrue(event, "l'évaluation doit créer un événement Calendrier")
        self.assertTrue(self.env["ensiasd.surveillance"].search_count(
            [("controle_id", "=", controle.id)]))
        controle.action_annuler()
        self.assertEqual(controle.state, "annule")
        self.assertFalse(controle.event_id, "l'événement doit être supprimé")
        self.assertFalse(event.exists())
        self.assertFalse(self.env["ensiasd.surveillance"].search_count(
            [("controle_id", "=", controle.id)]), "les surveillances doivent être retirées")
        # le créneau libéré accepte une nouvelle activité
        nouvelle = self.env["ensiasd.controle"].create({
            "date_activite": "2026-12-15", "heure_debut": 10.0, "duree_heures": 1.0,
            "module_id": self.mod1.id, "professeur_id": self.prof_b.id, "salle": "SL"})
        self.assertTrue(nouvelle.id)

    # ------------------------------------------------------------ notes
    def test_rg18_note_sans_evaluation_passee_refusee(self):
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.note"].create({
                "etudiant_id": self.etu.id, "module_id": self.mod2.id,
                "type": "examen", "session": "normale", "valeur": 12.0})
        self.assertIn("RG-18", str(ctx.exception),
                      "aucune évaluation pour TT-M2 : la note doit être refusée")

    def test_rg18_lien_automatique_a_levaluation(self):
        note = self.env["ensiasd.note"].create({
            "etudiant_id": self.etu.id, "module_id": self.mod1.id,
            "type": "controle", "session": "normale", "valeur": 12.5})
        self.assertEqual(note.controle_id, self.ctrl1,
                         "la note doit être rattachée automatiquement au contrôle du module")

    def test_rg15_double_saisie_refusee(self):
        self.env["ensiasd.note"].create({
            "etudiant_id": self.etu.id, "module_id": self.mod1.id,
            "type": "controle", "session": "normale", "valeur": 12.0})
        with self.assertRaises(Exception) as ctx:
            self.env["ensiasd.note"].create({
                "etudiant_id": self.etu.id, "module_id": self.mod1.id,
                "type": "controle", "session": "normale", "valeur": 13.0})
        self.assertTrue(
            "RG-15" in str(ctx.exception) or "check_note_uniq" in str(ctx.exception),
            "la double saisie doit être rejetée, message : %s" % ctx.exception)

    def test_rg04_etudiant_hors_filiere_refuse(self):
        autre = self.env["ensiasd.filiere"].create({
            "code": "TST2", "name": "Autre filière", "annee_id": self.annee.id})
        autre_etu = self.env["ensiasd.etudiant"].create({
            "matricule": "TE-03", "nom": "Autre", "prenom": "Etu",
            "filiere_id": autre.id, "annee_id": self.annee.id})
        with self.assertRaises(ValidationError) as ctx:
            self.env["ensiasd.note"].create({
                "etudiant_id": autre_etu.id, "module_id": self.mod1.id,
                "type": "controle", "session": "normale", "valeur": 10.0})
        self.assertIn("RG-04", str(ctx.exception))

    def test_rg19_finale_protegee_contre_le_professeur(self):
        Note = self.env["ensiasd.note"]
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "controle", "session": "normale", "valeur": 12.0})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "examen", "session": "normale", "valeur": 14.0})
        Note.calculer_notes_finales(module_id=self.mod1.id)
        finale = Note.search([("etudiant_id", "=", self.etu.id),
                              ("module_id", "=", self.mod1.id), ("type", "=", "finale")])
        self.assertEqual(len(finale), 1)
        self.prof_a.action_creer_compte()
        EnvProf = self.env(user=self.prof_a.user_id.id)
        with self.assertRaises((UserError, ValidationError),
                               msg="RG-19 : pas de modification d'une finale par un prof"):
            EnvProf["ensiasd.note"].browse(finale.id).write({"valeur": 18.0})
        with self.assertRaises((UserError, ValidationError),
                               msg="RG-19 : pas de création de finale par un prof"):
            EnvProf["ensiasd.note"].create({
                "etudiant_id": self.etu2.id, "module_id": self.mod1.id,
                "type": "finale", "valeur": 15.0})
        with self.assertRaises(UserError,
                               msg="RG-19 : le calcul des finales est réservé à l'administration"):
            EnvProf["ensiasd.note"].calculer_notes_finales(module_id=self.mod1.id)

    def test_calcul_finale_formule_exacte_et_absence_ignoree(self):
        Note = self.env["ensiasd.note"]
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "controle", "session": "normale", "valeur": 12.0})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "examen", "session": "normale", "valeur": 14.0})
        Note.calculer_notes_finales(module_id=self.mod1.id)
        finale = Note.search([("etudiant_id", "=", self.etu.id),
                              ("module_id", "=", self.mod1.id), ("type", "=", "finale")])
        self.assertEqual(len(finale), 1)
        self.assertAlmostEqual(finale.valeur, round(0.4 * 12 + 0.6 * 14, 2), places=2,
                               msg="finale = 40 % contrôle + 60 % examen")
        # absence examen : pas de finale
        etu3 = self.env["ensiasd.etudiant"].create({
            "matricule": "TE-04", "nom": "Etu", "prenom": "Trois",
            "filiere_id": self.filiere.id, "annee_id": self.annee.id})
        Note.create({"etudiant_id": etu3.id, "module_id": self.mod1.id,
                     "type": "controle", "session": "normale", "valeur": 10.0})
        Note.create({"etudiant_id": etu3.id, "module_id": self.mod1.id,
                     "type": "examen", "session": "normale", "valeur": 0.0, "absent": True})
        Note.calculer_notes_finales(module_id=self.mod1.id)
        self.assertFalse(Note.search([("etudiant_id", "=", etu3.id), ("type", "=", "finale")]),
                         "une absence non régularisée bloque la note finale")

    def test_moyenne_ponderee_par_coefficients(self):
        Note = self.env["ensiasd.note"]
        ctrl2 = self.env["ensiasd.controle"].create({
            "date_activite": "2026-12-11", "heure_debut": 14.0, "duree_heures": 1.5,
            "module_id": self.mod2.id, "professeur_id": self.prof_a.id, "salle": "S-M2"})
        exam2 = self.env["ensiasd.examen"].create({
            "date_activite": "2026-12-11", "heure_debut": 16.0, "duree_heures": 2.0,
            "module_id": self.mod2.id, "professeur_id": self.prof_a.id, "salle": "S-M2"})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "controle", "valeur": 10.0})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod1.id,
                     "type": "examen", "valeur": 10.0})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod2.id,
                     "type": "controle", "valeur": 16.0})
        Note.create({"etudiant_id": self.etu.id, "module_id": self.mod2.id,
                     "type": "examen", "valeur": 16.0})
        Note.calculer_notes_finales()
        self.etu.invalidate_recordset(["moyenne_generale", "nb_modules_valides"])
        # finales : 10.00 (coef 3) et 16.00 (coef 2) → moyenne = 130/5 = 26.0/2 modules
        self.assertAlmostEqual(self.etu.moyenne_generale, (10 * 3 + 16 * 2) / 5, places=2,
                               msg="moyenne pondérée par les coefficients des modules")
        self.assertEqual(self.etu.nb_modules_valides, 2)

    # ------------------------------------------------------------ supports
    def test_rg12_support_hors_modules_refuse(self):
        import base64
        self.prof_b.action_creer_compte()
        EnvProf = self.env(user=self.prof_b.user_id.id)
        pdf = b"%PDF-1.4 test"
        with self.assertRaises((UserError, AccessError)) as ctx:
            EnvProf["ensiasd.support"].create({
                "name": "Support hors module",
                "module_id": self.mod2.id,   # seul prof_a assure TT-M2
                "professeur_id": self.prof_b.id,
                "fichier": base64.b64encode(pdf).decode("ascii"),
                "fichier_nom": "test.pdf"})
        self.assertTrue(
            "RG-12" in str(ctx.exception) or "Access" in type(ctx.exception).__name__
            or "acces" in str(ctx.exception).lower(),
            "le dépôt hors module doit être refusé, message : %s" % ctx.exception)
