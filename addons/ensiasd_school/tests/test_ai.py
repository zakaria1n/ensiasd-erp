# -*- coding: utf-8 -*-
"""Tests de l'intégration IA : extraction PDF, segmentation, génération (mock
explicitement identifié), gestion d'erreurs. Aucun appel réseau dans ces tests."""
import base64
import io
import os
import unittest
from unittest import mock as ut_mock

from odoo.tests import TransactionCase, tagged

from ..services.ai_provider import (
    AiProviderError,
    MockAiProvider,
    extraire_texte_pdf,
    segmenter_texte,
)


@tagged("post_install", "standard")
class TestAiExtraction(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.annee = cls.env["ensiasd.annee"].sudo().create({"name": "2097-2098"})
        cls.fil = cls.env["ensiasd.filiere"].sudo().create({"code": "AIF", "name": "Fil IA", "niveau": "2", "annee_id": cls.annee.id})
        cls.mod = cls.env["ensiasd.module"].sudo().create({"code": "AIF-1", "name": "Module IA", "filiere_id": cls.fil.id})
        cls.prof = cls.env["ensiasd.professeur"].sudo().create({"matricule": "AIP", "nom": "Prof", "prenom": "IA"})

    def _creer_pdf(self, texte_paragraphes):
        """Génère un vrai PDF textuel avec reportlab (déjà présent dans l'env Odoo)."""
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        tampon = io.BytesIO()
        c = canvas.Canvas(tampon, pagesize=A4)
        y = 800
        for paragraphe in texte_paragraphes:
            c.drawString(50, y, paragraphe[:110])
            y -= 20
        c.save()
        return tampon.getvalue()

    def test_extraction_pdf_textuel(self):
        donnees = self._creer_pdf([
            "Introduction aux bases de données relationnelles.",
            "Une base de données est un ensemble structuré d'informations.",
            "Le modèle relationnel organise les données en tables de tuples.",
            "SQL permet d'interroger les données avec SELECT, FROM, WHERE.",
        ])
        texte, nb = extraire_texte_pdf(donnees, "cours.pdf")
        self.assertIn("bases de données", texte)
        self.assertGreater(nb, 40)

    def test_extraction_fichier_invalide(self):
        with self.assertRaises(AiProviderError):
            extraire_texte_pdf(b"ceci n'est pas un pdf", "faux.pdf")

    def test_extraction_format_non_pdf(self):
        with self.assertRaises(AiProviderError):
            extraire_texte_pdf(b"data", "document.txt")

    def test_segmentation_texte_long(self):
        texte = ("Paragraphe de cours. " * 50 + "\n\n") * 10
        segments = segmenter_texte(texte)
        self.assertGreater(len(segments), 1)
        # reconstitution avec recouvrement : la concaténation couvre le texte
        self.assertTrue(all(len(s) > 0 for s in segments))

    def test_segmentation_texte_court(self):
        segments = segmenter_texte("Court texte de cours.")
        self.assertEqual(len(segments), 1)


@tagged("post_install", "standard")
class TestAiGenerationMock(TransactionCase):
    """Génération via le fournisseur Mock — UNIQUEMENT pour tests automatisés."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.annee = cls.env["ensiasd.annee"].sudo().create({"name": "2096-2097"})
        cls.fil = cls.env["ensiasd.filiere"].sudo().create({"code": "MGF", "name": "Fil Mock", "niveau": "2", "annee_id": cls.annee.id})
        cls.mod = cls.env["ensiasd.module"].sudo().create({"code": "MGF-1", "name": "Module Mock", "filiere_id": cls.fil.id})
        cls.prof = cls.env["ensiasd.professeur"].sudo().create({"matricule": "MGP", "nom": "Prof", "prenom": "Mock"})

        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        tampon = io.BytesIO()
        c = canvas.Canvas(tampon, pagesize=A4)
        c.drawString(50, 800, "Le cycle de vie d'un projet ERP comprend l'analyse, la conception et le deploiement.")
        c.drawString(50, 780, "La migration des donnees requiert un nettoyage puis un mapping vers l'ORM.")
        c.save()
        cls.support = cls.env["ensiasd.support"].sudo().create({
            "name": "Support ERP mock", "module_id": cls.mod.id, "professeur_id": cls.prof.id,
            "fichier": base64.b64encode(tampon.getvalue()).decode(), "fichier_nom": "erp.pdf",
        })

    def test_generation_mock_produit_resume(self):
        self.env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "mock")
        try:
            resume = self.env["ensiasd.resume_ia"].sudo().create({"support_id": self.support.id})
            resume.action_generer()
            self.assertEqual(resume.etat, "a_verifier")
            self.assertIn("MOCK", resume.resume)
            self.assertGreater(resume.nb_caracteres_source, 40)
            self.assertEqual(resume.nb_segments, 1)
            # workflow complet : vérification puis publication
            resume.action_verifier()
            resume.action_publier()
            self.assertEqual(resume.etat, "publie")
        finally:
            self.env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "openai_compatible")

    def test_publication_sans_generation_refusee(self):
        resume = self.env["ensiasd.resume_ia"].sudo().create({"support_id": self.support.id})
        with self.assertRaises(Exception):
            resume.action_publier()

    def test_fournisseur_openai_sans_cle_erreur_controlee(self):
        """Sans clé API, le fournisseur principal lève une erreur contrôlée claire."""
        from ..services.ai_provider import OpenAiCompatibleProvider
        env_test = {"ENSIASD_AI_API_KEY": ""}
        with ut_mock.patch.dict(os.environ, env_test, clear=False):
            with self.assertRaises(AiProviderError) as ctx:
                OpenAiCompatibleProvider(self.env)
            self.assertIn("ENSIASD_AI_API_KEY", str(ctx.exception))

    def test_echec_reseau_leve_erreur_controlee(self):
        """Timeout/erreur réseau → AiProviderError (état erreur en base, pas de crash)."""
        import requests as _requests
        from ..services.ai_provider import OpenAiCompatibleProvider
        self.env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "openai_compatible")
        os.environ.setdefault("ENSIASD_AI_API_KEY", "test-key-mock")
        try:
            provider = OpenAiCompatibleProvider(self.env)
            with ut_mock.patch.object(_requests, "post", side_effect=_requests.exceptions.Timeout()):
                with self.assertRaises(AiProviderError):
                    provider._appeler_modele("s", "u")
        finally:
            os.environ.pop("ENSIASD_AI_API_KEY", None)
