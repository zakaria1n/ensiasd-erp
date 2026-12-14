# -*- coding: utf-8 -*-
"""Identité partagée des étudiants et des professeurs.

Une personne = UN SEUL contact Odoo (res.partner), partagé par sa fiche scolaire, son
compte utilisateur et, pour un professeur, sa fiche employé. Toute modification des
coordonnées dans la fiche scolaire est répercutée sur le contact (module Contacts).
"""
import os
import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdPersonMixin(models.AbstractModel):
    _name = "ensiasd.person.mixin"
    _description = "Identité d'une personne (étudiant ou professeur)"
    _inherit = ["mail.thread"]

    nom = fields.Char("Nom", required=True, tracking=True)
    prenom = fields.Char("Prénom", required=True, tracking=True)
    email = fields.Char("Email")
    telephone = fields.Char("Téléphone")
    partner_id = fields.Many2one("res.partner", "Contact", ondelete="restrict")
    user_id = fields.Many2one("res.users", "Compte utilisateur", ondelete="set null", copy=False)

    @api.constrains("email")
    def _check_email(self):
        for rec in self:
            if rec.email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", rec.email):
                raise ValidationError("Adresse email invalide : %s" % rec.email)

    def _nom_complet(self):
        self.ensure_one()
        return "%s %s" % (self.nom or "", self.prenom or "")

    def _vals_partenaire(self):
        self.ensure_one()
        return {"name": self._nom_complet(), "email": self.email or False, "phone": self.telephone or False}

    def _vals_partenaire_specifiques(self):
        """Catégories de contact et note propres au type de personne."""
        return {}

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._creer_partenaires_manquants()
        return records

    def write(self, vals):
        res = super().write(vals)
        if set(vals) & {"nom", "prenom", "email", "telephone"}:
            self._sync_vers_partenaire()
        return res

    def _creer_partenaires_manquants(self):
        Partner = self.env["res.partner"]
        for rec in self:
            if not rec.partner_id:
                rec.partner_id = Partner.create({**rec._vals_partenaire(), **rec._vals_partenaire_specifiques()})

    def _sync_vers_partenaire(self):
        """RG d'identité : le contact standard porte les mêmes coordonnées que la fiche scolaire."""
        for rec in self:
            if rec.partner_id:
                rec.partner_id.write({**rec._vals_partenaire(), **rec._vals_partenaire_specifiques()})

    def _creer_compte(self, groupe_xmlid, mot_de_passe_env):
        """Crée le compte utilisateur rattaché au contact existant.

        Élévation de privilège contrôlée : l'appelant doit avoir le droit d'écrire sur la
        fiche ; les groupes du compte créé sont fixés par le code (jamais fournis par le client).
        """
        self.check_access("write")
        Users = self.env["res.users"].sudo()
        groupe = self.env.ref(groupe_xmlid)
        mot_de_passe = os.environ.get(mot_de_passe_env)
        # La langue française n'est attribuée que si elle est installée dans la base
        langue_fr = self.env["res.lang"].search_count([("code", "=", "fr_FR")]) > 0
        for rec in self:
            if rec.user_id:
                continue
            login = rec.email or "%s@etu.ensiasd.uiz.ac.ma" % (rec.matricule or "sans.matricule").lower()
            vals = {
                "name": rec._nom_complet(),
                "login": login,
                "email": rec.email or login,
                "partner_id": rec.partner_id.id,
                "group_ids": [(6, 0, [groupe.id])],
                "tz": "Africa/Casablanca",
            }
            if langue_fr:
                vals["lang"] = "fr_FR"
            if mot_de_passe:
                vals["password"] = mot_de_passe
            user = Users.create(vals)
            rec.user_id = user
