# -*- coding: utf-8 -*-
"""Tests de sécurité : RG-05, RG-06, RG-07, RG-14 — permissions réellement appliquées."""
import base64

from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "standard")
class TestSecurity(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        Users = cls.env["res.users"].sudo()
        g_admin = cls.env.ref("ensiasd_school.group_ensiasd_admin")
        g_prof = cls.env.ref("ensiasd_school.group_ensiasd_professeur")
        g_etu = cls.env.ref("ensiasd_school.group_ensiasd_etudiant")
        g_internal = cls.env.ref("base.group_user")

        cls.annee = cls.env["ensiasd.annee"].sudo().create({"name": "2098-2099"})
        cls.fil_gi = cls.env["ensiasd.filiere"].sudo().create({"code": "SGI", "name": "GI Sec", "niveau": "2", "annee_id": cls.annee.id})
        cls.fil_sd = cls.env["ensiasd.filiere"].sudo().create({"code": "SSD", "name": "SDIA Sec", "niveau": "2", "annee_id": cls.annee.id})
        cls.mod_gi = cls.env["ensiasd.module"].sudo().create({"code": "SGI-1", "name": "Module GI Sec", "filiere_id": cls.fil_gi.id})
        cls.mod_sd = cls.env["ensiasd.module"].sudo().create({"code": "SSD-1", "name": "Module SD Sec", "filiere_id": cls.fil_sd.id})

        cls.prof_a = cls.env["ensiasd.professeur"].sudo().create({"matricule": "SP1", "nom": "ProfA", "prenom": "T", "module_ids": [(6, 0, [cls.mod_gi.id])]})
        cls.prof_b = cls.env["ensiasd.professeur"].sudo().create({"matricule": "SP2", "nom": "ProfB", "prenom": "T", "module_ids": [(6, 0, [cls.mod_sd.id])]})

        cls.user_admin = Users.create({"name": "Adm Test", "login": "test_adm_sec", "password": "x", "group_ids": [(6, 0, [g_internal.id, g_admin.id])]})
        cls.user_prof_a = Users.create({"name": "ProfA", "login": "test_prof_a", "password": "x", "group_ids": [(6, 0, [g_internal.id, g_prof.id])]})
        cls.user_prof_b = Users.create({"name": "ProfB", "login": "test_prof_b", "password": "x", "group_ids": [(6, 0, [g_internal.id, g_prof.id])]})
        cls.user_etu1 = Users.create({"name": "Étu1", "login": "test_etu1", "password": "x", "group_ids": [(6, 0, [g_internal.id, g_etu.id])]})
        cls.user_etu2 = Users.create({"name": "Étu2", "login": "test_etu2", "password": "x", "group_ids": [(6, 0, [g_internal.id, g_etu.id])]})
        cls.prof_a.user_id = cls.user_prof_a
        cls.prof_b.user_id = cls.user_prof_b

        cls.etu1 = cls.env["ensiasd.etudiant"].sudo().create({
            "matricule": "SE1", "nom": "Étu", "prenom": "Un", "filiere_id": cls.fil_gi.id, "user_id": cls.user_etu1.id,
        })
        cls.etu2 = cls.env["ensiasd.etudiant"].sudo().create({
            "matricule": "SE2", "nom": "Étu", "prenom": "Deux", "filiere_id": cls.fil_sd.id, "user_id": cls.user_etu2.id,
        })

        cls.note_gi = cls.env["ensiasd.note"].sudo().create({
            "etudiant_id": cls.etu1.id, "module_id": cls.mod_gi.id, "type": "controle", "valeur": 14.0,
        })
        cls.note_sd = cls.env["ensiasd.note"].sudo().create({
            "etudiant_id": cls.etu2.id, "module_id": cls.mod_sd.id, "type": "controle", "valeur": 11.0,
        })

    # ------------------------------------------------------- RG-06/07 : notes
    def test_rg06_etudiant_ne_peut_pas_modifier(self):
        with self.assertRaises(AccessError):
            self.note_gi.with_user(self.user_etu1).write({"valeur": 20.0})
        with self.assertRaises(AccessError):
            self.env["ensiasd.note"].with_user(self.user_etu1).create({
                "etudiant_id": self.etu1.id, "module_id": self.mod_gi.id, "type": "examen", "valeur": 15.0,
            })

    def test_rg07_etudiant_ne_voit_que_ses_notes(self):
        notes_etu1 = self.env["ensiasd.note"].with_user(self.user_etu1).search([])
        self.assertTrue(all(n.etudiant_id.id == self.etu1.id for n in notes_etu1))
        self.assertIn(self.note_gi.id, notes_etu1.ids)
        self.assertNotIn(self.note_sd.id, notes_etu1.ids)

    # ------------------------------------------------------- RG-05 : prof
    def test_rg05_prof_voit_notes_de_ses_modules(self):
        notes_prof_a = self.env["ensiasd.note"].with_user(self.user_prof_a).search([])
        self.assertIn(self.note_gi.id, notes_prof_a.ids)
        self.assertNotIn(self.note_sd.id, notes_prof_a.ids)

    def test_rg05_prof_ne_modifie_que_ses_modules(self):
        # serveur : le prof A peut modifier une note de son module
        self.note_gi.with_user(self.user_prof_a).write({"valeur": 15.0})
        # serveur : tentative sur module hors affectation → UserError (même si la règle cache l'enregistrement)
        note_autre = self.env["ensiasd.note"].sudo().create({
            "etudiant_id": self.etu2.id, "module_id": self.mod_sd.id, "type": "examen", "valeur": 10.0,
        })
        with self.assertRaises((UserError, AccessError)):
            note_autre.with_user(self.user_prof_a).write({"valeur": 18.0})

    # --------------------------------------------------- RG-14 : supports/résumés
    def test_rg14_etudiant_voit_uniquement_les_publics(self):
        Support = self.env["ensiasd.support"].sudo()
        support_publie = Support.create({
            "name": "Cours publié", "module_id": self.mod_gi.id, "professeur_id": self.prof_a.id,
            "fichier": base64.b64encode(b"data").decode(), "fichier_nom": "c1.pdf",
        })
        support_brouillon = Support.create({
            "name": "Cours caché", "module_id": self.mod_gi.id, "professeur_id": self.prof_a.id,
            "fichier": base64.b64encode(b"data").decode(), "fichier_nom": "c2.pdf",
        })
        support_autre_fil = Support.create({
            "name": "Cours autre filière", "module_id": self.mod_sd.id, "professeur_id": self.prof_b.id,
            "fichier": base64.b64encode(b"data").decode(), "fichier_nom": "c3.pdf",
        })
        support_publie.action_publier()
        Resume = self.env["ensiasd.resume_ia"].sudo()
        resume_publie = Resume.create({"support_id": support_publie.id})
        resume_publie.write({"resume": "<p>ok</p>", "etat": "a_verifier"})
        resume_publie.action_publier()
        resume_brouillon = Resume.create({"support_id": support_brouillon.id})

        vus = self.env["ensiasd.support"].with_user(self.user_etu1).search([])
        self.assertIn(support_publie.id, vus.ids)
        self.assertNotIn(support_brouillon.id, vus.ids)
        self.assertNotIn(support_autre_fil.id, vus.ids)

        resumes_vus = self.env["ensiasd.resume_ia"].with_user(self.user_etu1).search([])
        self.assertIn(resume_publie.id, resumes_vus.ids)
        self.assertNotIn(resume_brouillon.id, resumes_vus.ids)

    def test_prof_supports_limite_aux_siens(self):
        Support = self.env["ensiasd.support"].sudo()
        s_a = Support.create({
            "name": "Support A", "module_id": self.mod_gi.id, "professeur_id": self.prof_a.id,
            "fichier": base64.b64encode(b"data").decode(), "fichier_nom": "a.pdf",
        })
        s_b = Support.create({
            "name": "Support B", "module_id": self.mod_sd.id, "professeur_id": self.prof_b.id,
            "fichier": base64.b64encode(b"data").decode(), "fichier_nom": "b.pdf",
        })
        vus = self.env["ensiasd.support"].with_user(self.user_prof_a).search([])
        self.assertIn(s_a.id, vus.ids)
        self.assertNotIn(s_b.id, vus.ids)

    def test_etudiant_fiche_personnelle_seulement(self):
        etus_vus = self.env["ensiasd.etudiant"].with_user(self.user_etu1).search([])
        self.assertIn(self.etu1.id, etus_vus.ids)
        self.assertNotIn(self.etu2.id, etus_vus.ids)
