# -*- coding: utf-8 -*-
"""Tests V2 de la matrice de sécurité inter-profils (contrôles côté serveur).

Chaque test agit avec l'utilisateur du profil (pas de sudo) et vérifie à la
fois ce qui est PERMIS (lecture de ses données) et ce qui est INTERDIT
(données d'autrui, écritures hors périmètre), conformément au RG-05 à RG-07
et RG-14.
"""
import base64
from datetime import date

from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSecuriteProfils(TransactionCase):

    def setUp(self):
        super().setUp()
        Env = self.env
        self.annee = Env["ensiasd.annee"].search([("name", "=", "2026-2027")], limit=1)
        # deux filières pour les contrôles croisés
        self.fil1 = Env["ensiasd.filiere"].create({
            "code": "SEC1", "name": "Filière sécurité 1", "annee_id": self.annee.id})
        self.fil2 = Env["ensiasd.filiere"].create({
            "code": "SEC2", "name": "Filière sécurité 2", "annee_id": self.annee.id})
        self.prof1 = Env["ensiasd.professeur"].create({
            "matricule": "TS-01", "nom": "Enseignant", "prenom": "Un",
            "module_ids": [(0, 0, {"code": "TS-M1", "name": "Module S1",
                                   "filiere_id": self.fil1.id, "coefficient": 2})]})
        self.prof2 = Env["ensiasd.professeur"].create({
            "matricule": "TS-02", "nom": "Enseignant", "prenom": "Deux",
            "module_ids": [(0, 0, {"code": "TS-M2", "name": "Module S2",
                                   "filiere_id": self.fil2.id, "coefficient": 2})]})
        self.mod1 = self.prof1.module_ids
        self.mod2 = self.prof2.module_ids
        self.etu1 = Env["ensiasd.etudiant"].create({
            "matricule": "TS-E1", "nom": "Etudiant", "prenom": "Un",
            "filiere_id": self.fil1.id, "annee_id": self.annee.id,
            "email": "etu.sec1@etu.ensiasd.uiz.ac.ma"})
        self.etu2 = Env["ensiasd.etudiant"].create({
            "matricule": "TS-E2", "nom": "Etudiant", "prenom": "Deux",
            "filiere_id": self.fil1.id, "annee_id": self.annee.id,
            "email": "etu.sec2@etu.ensiasd.uiz.ac.ma"})
        self.etu3 = Env["ensiasd.etudiant"].create({
            "matricule": "TS-E3", "nom": "Etudiant", "prenom": "Trois",
            "filiere_id": self.fil2.id, "annee_id": self.annee.id,
            "email": "etu.sec3@etu.ensiasd.uiz.ac.ma"})
        self.etu1.action_creer_compte()
        self.etu2.action_creer_compte()
        self.etu3.action_creer_compte()
        self.prof1.action_creer_compte()
        self.prof2.action_creer_compte()
        # quatrième étudiant de fil1 pour les tests de saisie sans doublon RG-15
        self.etu4 = Env["ensiasd.etudiant"].create({
            "matricule": "TS-E4", "nom": "Etudiant", "prenom": "Quatre",
            "filiere_id": self.fil1.id, "annee_id": self.annee.id,
            "email": "etu.sec4@etu.ensiasd.uiz.ac.ma"})
        # évaluations passées + notes
        self.ctrl1 = Env["ensiasd.controle"].create({
            "date_activite": "2026-12-11", "heure_debut": 8.0, "duree_heures": 1.5,
            "module_id": self.mod1.id, "professeur_id": self.prof1.id, "salle": "SS1"})
        Env["ensiasd.note"].create({"etudiant_id": self.etu1.id, "module_id": self.mod1.id,
                                    "type": "controle", "valeur": 14.0})
        Env["ensiasd.note"].create({"etudiant_id": self.etu2.id, "module_id": self.mod1.id,
                                    "type": "controle", "valeur": 9.0})
        self.support = Env["ensiasd.support"].create({
            "name": "Support public S1",
            "module_id": self.mod1.id, "professeur_id": self.prof1.id,
            "fichier": base64.b64encode(b"%PDF-1.4 contenu de test").decode("ascii"),
            "fichier_nom": "support_test.pdf"})
        self.support.action_publier()

    # ------------------------------------------------------------ RG-06 / RG-07 : notes
    def test_etudiant_lit_ses_notes_seulement(self):
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        notes = EnvEtu1["ensiasd.note"].search([])
        self.assertEqual(
            set(notes.mapped("etudiant_id.id")), {self.etu1.id},
            "l'étudiant ne doit voir que ses propres notes (RG-07)")

    def test_etudiant_ne_cree_ni_ne_modifie_une_note(self):
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        with self.assertRaises(AccessError, msg="RG-06 : pas de création"):
            EnvEtu1["ensiasd.note"].create({
                "etudiant_id": self.etu1.id, "module_id": self.mod1.id,
                "type": "controle", "valeur": 18.0})
        note = EnvEtu1["ensiasd.note"].search([], limit=1)
        with self.assertRaises(AccessError, msg="RG-06 : pas de modification"):
            note.write({"valeur": 20.0})
        with self.assertRaises(AccessError, msg="RG-06 : pas de suppression"):
            note.unlink()

    # ------------------------------------------------------------ RG-05 : professeur
    def test_professeur_limite_aux_notes_de_ses_modules(self):
        EnvProf1 = self.env(user=self.prof1.user_id.id)
        notes = EnvProf1["ensiasd.note"].search([])
        self.assertFalse(notes.filtered(lambda n: n.module_id == self.mod2),
                         "le prof ne doit voir que les notes de ses modules")
        # saisie autorisée dans son module…
        note = EnvProf1["ensiasd.note"].create({
            "etudiant_id": self.etu4.id, "module_id": self.mod1.id,
            "type": "controle", "valeur": 12.0})
        self.assertTrue(note.id, "le prof peut créer une note de son module (A-13 corrigé)")
        # …refusée hors module (double barrière : domaine + contrôle serveur)
        with self.assertRaises((AccessError, UserError), msg="RG-05"):
            EnvProf1["ensiasd.note"].create({
                "etudiant_id": self.etu3.id, "module_id": self.mod2.id,
                "type": "controle", "valeur": 12.0})
        with self.assertRaises((AccessError, UserError), msg="RG-05 à la modification"):
            note.write({"module_id": self.mod2.id})

    def test_professeur_ne_lit_que_ses_seances(self):
        Seance = self.env["ensiasd.seance"]
        mienne = Seance.create({
            "date_activite": "2026-12-16", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod1.id, "professeur_id": self.prof1.id, "salle": "SP1"})
        Seance.create({
            "date_activite": "2026-12-16", "heure_debut": 10.5, "heure_fin": 12.5,
            "module_id": self.mod2.id, "professeur_id": self.prof2.id, "salle": "SP2"})
        EnvProf1 = self.env(user=self.prof1.user_id.id)
        vues = EnvProf1["ensiasd.seance"].search([])
        self.assertEqual(set(vues.ids), {mienne.id},
                         "le prof ne voit que son propre emploi du temps")

    def test_professeur_ne_peut_pas_annuler_une_evaluation(self):
        EnvProf1 = self.env(user=self.prof1.user_id.id)
        with self.assertRaises(AccessError,
                               msg="l'évaluation est un objet d'administration"):
            EnvProf1["ensiasd.controle"].browse(self.ctrl1.id).action_annuler()

    # ------------------------------------------------------------ A-11 : portail étudiant
    def test_etudiant_portal_naccede_pas_aux_employes(self):
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        with self.assertRaises(AccessError, msg="un étudiant portal ne lit pas hr.employee"):
            EnvEtu1["hr.employee"].search([])

    def test_etudiant_portal_ne_laisse_fuir_aucun_partenaire(self):
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        partenaires = EnvEtu1["res.partner"].search([])
        noms = set(partenaires.mapped("name"))
        self.assertNotIn("Enseignant Un", noms,
                         "la fiche contact du professeur doit rester invisible")
        self.assertNotIn("Etudiant Deux", noms,
                         "les contacts des autres étudiants doivent rester invisibles")

    def test_etudiant_portal_ne_lit_que_les_profs_de_sa_filiere(self):
        EnvEtu3 = self.env(user=self.etu3.user_id.id)
        profs = EnvEtu3["ensiasd.professeur"].search([])
        self.assertNotIn(self.prof1.id, profs.ids,
                         "les enseignants de l'autre filière restent invisibles")

    def test_etudiant_portal_voit_sa_filiere_seulement(self):
        EnvEtu3 = self.env(user=self.etu3.user_id.id)
        filieres = EnvEtu3["ensiasd.filiere"].search([])
        self.assertEqual(set(filieres.ids), {self.fil2.id},
                         "l'étudiant ne consulte que sa filière")
        modules = EnvEtu3["ensiasd.module"].search([])
        self.assertFalse(modules.filtered(lambda m: m.filiere_id == self.fil1))

    # ------------------------------------------------------------ RG-14 : supports / résumés
    def test_etudiant_ne_voit_que_les_supports_publies_de_sa_filiere(self):
        brouillon = self.env["ensiasd.support"].create({
            "name": "Support brouillon",
            "module_id": self.mod1.id, "professeur_id": self.prof1.id,
            "fichier": base64.b64encode(b"%PDF-1.4 brouillon").decode("ascii"),
            "fichier_nom": "brouillon.pdf"})
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        vus = EnvEtu1["ensiasd.support"].search([])
        self.assertIn(self.support.id, vus.ids, "le support publié de sa filière est visible")
        self.assertNotIn(brouillon.id, vus.ids, "un brouillon reste invisible (RG-14)")
        EnvEtu3 = self.env(user=self.etu3.user_id.id)
        self.assertFalse(EnvEtu3["ensiasd.support"].search([]),
                         "les supports de l'autre filière sont invisibles")

    def test_piece_jointe_accessible_pour_leudiant_publie_seulement(self):
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        contenu = EnvEtu1["ensiasd.support"].browse(self.support.id).with_context(
            bin_size=False).fichier
        self.assertTrue(contenu, "l'étudiant doit pouvoir lire le fichier du support publié")
        brouillon = self.env["ensiasd.support"].create({
            "name": "Support brouillon 2",
            "module_id": self.mod1.id, "professeur_id": self.prof1.id,
            "fichier": base64.b64encode(b"%PDF-1.4 brouillon").decode("ascii"),
            "fichier_nom": "brouillon2.pdf"})
        with self.assertRaises(AccessError):
            EnvEtu1["ensiasd.support"].browse(brouillon.id).with_context(
                bin_size=False).fichier

    def test_etudiant_ne_voit_que_les_resumes_publies_de_sa_filiere(self):
        resume = self.env["ensiasd.resume_ia"].create({"support_id": self.support.id})
        resume.write({"resume": "<p>Résumé de test</p>", "etat": "a_verifier",
                      "verifie_par": self.prof1.user_id.id})
        EnvEtu1 = self.env(user=self.etu1.user_id.id)
        self.assertFalse(EnvEtu1["ensiasd.resume_ia"].search([]),
                         "un résumé non publié reste invisible (RG-14)")
        resume.action_publier()
        vus = EnvEtu1["ensiasd.resume_ia"].search([])
        self.assertEqual(vus.ids, [resume.id], "publié, il devient visible")

    def test_etudiant_portal_sans_acces_backoffice_notes_autres(self):
        """RG-07 renforcé : même via une recherche large, aucun retour inter-étudiants."""
        EnvEtu2 = self.env(user=self.etu2.user_id.id)
        toutes = EnvEtu2["ensiasd.note"].search([("module_id", "=", self.mod1.id)])
        self.assertEqual(set(toutes.mapped("etudiant_id.id")), {self.etu2.id})
