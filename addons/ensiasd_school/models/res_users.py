# -*- coding: utf-8 -*-
from odoo import fields, models


class ResUsers(models.Model):
    """Extension des utilisateurs : profils ENSIASD utilisables dans les domaines
    de sécurité (ir.access) et les filtres d'actions."""

    _inherit = "res.users"

    ensiasd_professeur_id = fields.Many2one(
        "ensiasd.professeur",
        "Profil professeur ENSIASD",
        compute="_compute_ensiasd_profils",
        search="_search_ensiasd_professeur",
    )
    ensiasd_etudiant_id = fields.Many2one(
        "ensiasd.etudiant",
        "Profil étudiant ENSIASD",
        compute="_compute_ensiasd_profils",
        search="_search_ensiasd_etudiant",
    )

    def _compute_ensiasd_profils(self):
        for user in self:
            user.ensiasd_professeur_id = self.env["ensiasd.professeur"].sudo().search(
                [("user_id", "=", user.id)], limit=1
            )
            user.ensiasd_etudiant_id = self.env["ensiasd.etudiant"].sudo().search(
                [("user_id", "=", user.id)], limit=1
            )

    def _search_ensiasd_professeur(self, operator, value):
        profs = self.env["ensiasd.professeur"].sudo().search([("user_id", operator, value)])
        return [("id", "in", profs.mapped("user_id").ids)]

    def _search_ensiasd_etudiant(self, operator, value):
        etudiants = self.env["ensiasd.etudiant"].sudo().search([("user_id", operator, value)])
        return [("id", "in", etudiants.mapped("user_id").ids)]
