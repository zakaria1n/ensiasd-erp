# -*- coding: utf-8 -*-
"""Tests V2 du flux IA asynchrone (fournisseur MOCK — aucun appel réseau).

Vérifie la file d'attente réelle : attente → en cours → à vérifier → publié,
prévention des demandes dupliquées, état d'erreur et relance, attribution de
la vérification humaine au professeur connecté (correctif A-17) et cascade
RG-13 résumé ↔ support.
"""
import base64

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

PDF_MINIMAL = (
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R"
    b"/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
    b"4 0 obj<</Length 60>>stream\n"
    b"BT /F1 12 Tf 72 720 Td (Introduction a l intelligence artificielle.) Tj ET\n"
    b"endstream endobj\n"
    b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
    b"trailer<</Root 1 0 R>>\n%%EOF"
)


@tagged("post_install", "-at_install")
class TestFluxIaAsync(TransactionCase):

    def setUp(self):
        super().setUp()
        Env = self.env
        icp = Env["ir.config_parameter"].sudo()
        icp.set_str("ensiasd_school.ai_provider", "mock")
        icp.set_str("ensiasd_school.ai_model", "mock-test")
        self.annee = Env["ensiasd.annee"].search([("name", "=", "2026-2027")], limit=1)
        self.filiere = Env["ensiasd.filiere"].create({
            "code": "IAA", "name": "Filière IA async", "annee_id": self.annee.id})
        self.prof = Env["ensiasd.professeur"].create({
            "matricule": "TA-01", "nom": "Enseignant", "prenom": "IA",
            "module_ids": [(0, 0, {"code": "TA-M1", "name": "Module IA",
                                   "filiere_id": self.filiere.id, "coefficient": 2})]})
        self.prof.action_creer_compte()
        self.module = self.prof.module_ids
        self.support = Env["ensiasd.support"].create({
            "name": "Chapitre test IA",
            "module_id": self.module.id, "professeur_id": self.prof.id,
            "fichier": base64.b64encode(PDF_MINIMAL).decode("ascii"),
            "fichier_nom": "chapitre_test.pdf"})
        self.Resume = Env["ensiasd.resume_ia"]

    def test_generation_asynchrone_jusqua_a_verifier(self):
        resume = self.Resume.create({"support_id": self.support.id})
        resume.action_generer()
        self.assertEqual(resume.etat, "attente", "la demande passe d'abord en file d'attente")
        self.assertEqual(resume.tentatives, 1)
        self.assertTrue(resume.date_soumission)
        # la tâche planifiée traite la file
        self.Resume._traiter_attente()
        self.assertEqual(resume.etat, "a_verifier")
        self.assertGreaterEqual(resume.nb_segments, 1, "le document a été découpé au moins en 1 segment")
        self.assertGreater(resume.nb_caracteres_source, 0)
        self.assertEqual(resume.modele_utilise, "mock-test",
                         "le nom du modèle réellement utilisé est tracé")
        self.assertIn("MOCK", resume.resume, "le contenu provient du fournisseur mock")

    def test_pas_de_demande_duplique_pour_un_meme_support(self):
        resume1 = self.Resume.create({"support_id": self.support.id})
        resume1.action_generer()
        resume2 = self.Resume.create({"support_id": self.support.id})
        with self.assertRaises(UserError, msg="une seule génération à la fois par support"):
            resume2.action_generer()

    def test_publication_exige_une_verification_humaine(self):
        resume = self.Resume.create({"support_id": self.support.id})
        resume.action_generer()
        self.Resume._traiter_attente()
        with self.assertRaises(UserError, msg="pas de publication sans relecture"):
            resume.action_publier()

    def test_verification_attribuee_au_professeur_connecte_a17(self):
        resume = self.Resume.create({"support_id": self.support.id})
        resume.action_generer()
        self.Resume._traiter_attente()
        EnvProf = self.env(user=self.prof.user_id.id)
        EnvProf["ensiasd.resume_ia"].browse(resume.id).action_verifier()
        self.assertEqual(resume.verifie_par, self.prof.user_id,
                         "la vérification est attribuée au professeur connecté, jamais à OdooBot")
        self.assertTrue(resume.verifie_le)
        resume.action_publier()
        self.assertEqual(resume.etat, "publie")
        self.assertTrue(resume.date_publication)

    def test_erreur_puis_relance(self):
        # fournisseur inconnu → la génération échoue et l'état l'exprime
        self.env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "inexistant")
        resume = self.Resume.create({"support_id": self.support.id})
        resume.action_generer()
        self.Resume._traiter_attente()
        self.assertEqual(resume.etat, "erreur", "l'échec doit être visible dans l'état")
        self.assertTrue(resume.message_erreur)
        # relance après retour au fournisseur mock
        self.env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "mock")
        resume.action_reprendre()
        self.assertEqual(resume.etat, "attente")
        self.assertEqual(resume.tentatives, 2, "chaque relance incrémente les tentatives")
        self.Resume._traiter_attente()
        self.assertEqual(resume.etat, "a_verifier")

    def test_rg13_cascade_support_resume(self):
        resume = self.Resume.create({"support_id": self.support.id})
        resume.action_generer()
        resume_id = resume.id
        self.support.unlink()
        self.assertFalse(self.Resume.search([("id", "=", resume_id)]),
                         "supprimer le support supprime ses résumés (RG-13)")

    def test_support_bouton_genere_un_resume_en_attente(self):
        self.support.action_generer_resume_ia()
        resumes = self.Resume.search([("support_id", "=", self.support.id)])
        self.assertEqual(len(resumes), 1)
        self.assertEqual(resumes.etat, "attente")
        with self.assertRaises(UserError, msg="deuxième clic : demande refusée, pas dupliquée"):
            self.support.action_generer_resume_ia()
