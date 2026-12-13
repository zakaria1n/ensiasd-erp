# -*- coding: utf-8 -*-
"""Tests unitaires des règles de gestion métier (RG-01 à RG-11)."""
from odoo.exceptions import ValidationError, UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "standard")
class TestSchoolModels(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.annee = cls.env["ensiasd.annee"].create({"name": "2099-2100"})
        cls.fil_gi = cls.env["ensiasd.filiere"].create({"code": "TGI", "name": "GI Test", "niveau": "2", "annee_id": cls.annee.id})
        cls.fil_sd = cls.env["ensiasd.filiere"].create({"code": "TSD", "name": "SDIA Test", "niveau": "2", "annee_id": cls.annee.id})
        cls.mod_gi = cls.env["ensiasd.module"].create({"code": "TGI-1", "name": "Module GI", "filiere_id": cls.fil_gi.id})
        cls.mod_sd = cls.env["ensiasd.module"].create({"code": "TSD-1", "name": "Module SD", "filiere_id": cls.fil_sd.id})
        cls.prof1 = cls.env["ensiasd.professeur"].create({"matricule": "TP1", "nom": "Prof", "prenom": "Un", "module_ids": [(6, 0, [cls.mod_gi.id])]})
        cls.prof2 = cls.env["ensiasd.professeur"].create({"matricule": "TP2", "nom": "Prof", "prenom": "Deux"})
        cls.etu_gi = cls.env["ensiasd.etudiant"].create({"matricule": "TE1", "nom": "Étu", "prenom": "GI", "filiere_id": cls.fil_gi.id})
        cls.etu_sd = cls.env["ensiasd.etudiant"].create({"matricule": "TE2", "nom": "Étu", "prenom": "SD", "filiere_id": cls.fil_sd.id})

    # ---------------------------------------------------------------- RG-01
    def test_rg01_matricule_etudiant_unique(self):
        with self.assertRaises(Exception):
            self.env["ensiasd.etudiant"].create({"matricule": "TE1", "nom": "Dup", "prenom": "X", "filiere_id": self.fil_gi.id})

    # ---------------------------------------------------------------- RG-02
    def test_rg02_matricule_prof_unique(self):
        with self.assertRaises(Exception):
            self.env["ensiasd.professeur"].create({"matricule": "TP1", "nom": "Dup", "prenom": "X"})

    # ---------------------------------------------------------------- RG-03
    def test_rg03_note_hors_bornes_rejetee(self):
        for valeur in (25.0, -3.0):
            with self.assertRaises(Exception):
                self.env["ensiasd.note"].sudo().create({
                    "etudiant_id": self.etu_gi.id, "module_id": self.mod_gi.id,
                    "type": "controle", "valeur": valeur,
                })

    def test_rg03_note_valide_acceptee(self):
        note = self.env["ensiasd.note"].sudo().create({
            "etudiant_id": self.etu_gi.id, "module_id": self.mod_gi.id,
            "type": "controle", "valeur": 15.5,
        })
        self.assertEqual(note.appreciation, "Bien")

    # ---------------------------------------------------------------- RG-04
    def test_rg04_etudiant_module_incompatibles(self):
        with self.assertRaises(ValidationError):
            self.env["ensiasd.note"].sudo().create({
                "etudiant_id": self.etu_gi.id, "module_id": self.mod_sd.id,
                "type": "controle", "valeur": 12.0,
            })

    # ---------------------------------------------------------------- RG-09
    def test_rg09_conflit_professeur_edt(self):
        self.env["ensiasd.seance"].create({
            "jour": "lundi", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS1",
        })
        with self.assertRaises(ValidationError):
            self.env["ensiasd.seance"].create({
                "jour": "lundi", "heure_debut": 9.5, "heure_fin": 11.5,
                "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS9",
            })

    def test_rg09_conflit_salle(self):
        self.env["ensiasd.seance"].create({
            "jour": "mardi", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS2",
        })
        with self.assertRaises(ValidationError):
            self.env["ensiasd.seance"].create({
                "jour": "mardi", "heure_debut": 9.5, "heure_fin": 11.5,
                "module_id": self.mod_gi.id, "professeur_id": self.prof2.id, "salle": "TS2",
            })

    def test_rg09_sans_conflit_accepte(self):
        self.env["ensiasd.seance"].create({
            "jour": "mercredi", "heure_debut": 8.5, "heure_fin": 10.5,
            "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS3",
        })
        seance = self.env["ensiasd.seance"].create({
            "jour": "mercredi", "heure_debut": 10.5, "heure_fin": 12.5,
            "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS3",
        })
        self.assertTrue(seance.id)

    # ---------------------------------------------------------------- RG-10
    def test_rg10_deux_surveillances_simultanees(self):
        common = {"date_eval": "2099-06-01", "heure_debut": 8.5, "duree_heures": 2.0, "salle": "TA1"}
        self.env["ensiasd.examen"].sudo().create({
            "name": "TEX-1", "module_id": self.mod_gi.id, "professeur_id": self.prof1.id,
            "surveillant_ids": [(6, 0, [self.prof2.id])], **common,
        })
        with self.assertRaises(ValidationError):
            self.env["ensiasd.examen"].sudo().create({
                "name": "TEX-2", "module_id": self.mod_sd.id, "professeur_id": self.prof1.id,
                "surveillant_ids": [(6, 0, [self.prof2.id])], **common,
            })

    def test_rg10_conflit_controle_examen(self):
        common = {"date_eval": "2099-06-02", "heure_debut": 10.5, "duree_heures": 2.0, "salle": "TA2"}
        self.env["ensiasd.controle"].sudo().create({
            "name": "TCT-1", "module_id": self.mod_gi.id, "professeur_id": self.prof1.id,
            "surveillant_ids": [(6, 0, [self.prof2.id])], **common,
        })
        with self.assertRaises(ValidationError):
            self.env["ensiasd.examen"].sudo().create({
                "name": "TEX-3", "module_id": self.mod_sd.id, "professeur_id": self.prof1.id,
                "surveillant_ids": [(6, 0, [self.prof2.id])], **common,
            })

    # ---------------------------------------------------------------- RG-11
    def test_rg11_heures_incoherentes(self):
        with self.assertRaises(ValidationError):
            self.env["ensiasd.seance"].create({
                "jour": "jeudi", "heure_debut": 19.0, "heure_fin": 18.0,
                "module_id": self.mod_gi.id, "professeur_id": self.prof1.id, "salle": "TS4",
            })

    # ------------------------------------------------------- note finale 40/60
    def test_note_finale_formule_configurable(self):
        Note = self.env["ensiasd.note"].sudo()
        Note.create({"etudiant_id": self.etu_gi.id, "module_id": self.mod_gi.id, "type": "controle", "valeur": 10.0})
        Note.create({"etudiant_id": self.etu_gi.id, "module_id": self.mod_gi.id, "type": "examen", "valeur": 20.0})
        Note.calculer_notes_finales(module_id=self.mod_gi.id)
        finale = Note.search([("etudiant_id", "=", self.etu_gi.id), ("module_id", "=", self.mod_gi.id), ("type", "=", "finale")])
        self.assertEqual(len(finale), 1)
        self.assertAlmostEqual(finale.valeur, 0.4 * 10.0 + 0.6 * 20.0, places=2)

    def test_note_finale_poids_personnalise(self):
        self.env["ir.config_parameter"].sudo().set_float("ensiasd_school.final_weight_control", 0.5)
        Note = self.env["ensiasd.note"].sudo()
        Note.create({"etudiant_id": self.etu_sd.id, "module_id": self.mod_sd.id, "type": "controle", "valeur": 8.0})
        Note.create({"etudiant_id": self.etu_sd.id, "module_id": self.mod_sd.id, "type": "examen", "valeur": 12.0})
        Note.calculer_notes_finales(module_id=self.mod_sd.id)
        finale = Note.search([("etudiant_id", "=", self.etu_sd.id), ("module_id", "=", self.mod_sd.id), ("type", "=", "finale")])
        self.assertAlmostEqual(finale.valeur, 10.0, places=2)
        self.env["ir.config_parameter"].sudo().set_float("ensiasd_school.final_weight_control", 0.4)

    # ------------------------------------------------- RG-12/13 : supports
    def test_rg12_support_module_requis(self):
        import base64
        with self.assertRaises(Exception):
            self.env["ensiasd.support"].create({
                "name": "Support sans module",
                "professeur_id": self.prof1.id,
                "fichier": base64.b64encode(b"placeholder").decode(),
                "fichier_nom": "test.pdf",
            })

    def test_rg13_resume_lie_a_son_support(self):
        import base64
        support = self.env["ensiasd.support"].create({
            "name": "Support de test", "module_id": self.mod_gi.id, "professeur_id": self.prof1.id,
            "fichier": base64.b64encode(b"placeholder").decode(), "fichier_nom": "cours.pdf",
        })
        resume = self.env["ensiasd.resume_ia"].create({"support_id": support.id})
        self.assertEqual(resume.support_id.id, support.id)
        self.assertEqual(resume.etat, "brouillon")
