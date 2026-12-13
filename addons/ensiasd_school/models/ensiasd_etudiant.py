# -*- coding: utf-8 -*-
import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdEtudiant(models.Model):
    """Étudiant inscrit dans une filière, relié à un contact et un utilisateur."""

    _name = "ensiasd.etudiant"
    _description = "Étudiant"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "matricule"

    nom = fields.Char("Nom", required=True, tracking=True)
    prenom = fields.Char("Prénom", required=True, tracking=True)
    matricule = fields.Char("Matricule", required=True, tracking=True, index=True)
    email = fields.Char("Email")
    telephone = fields.Char("Téléphone")
    date_naissance = fields.Date("Date de naissance")
    ville = fields.Char("Ville")
    filiere_id = fields.Many2one("ensiasd.filiere", "Filière", required=True, ondelete="restrict", tracking=True)
    groupe = fields.Char("Groupe")
    annee_id = fields.Many2one(
        "ensiasd.annee",
        "Année universitaire",
        required=True,
        default=lambda self: self.env["ensiasd.annee"].search([("est_courante", "=", True)], limit=1),
    )
    partner_id = fields.Many2one(
        "res.partner", "Contact", help="Fiche contact standard Odoo associée à l'étudiant."
    )
    user_id = fields.Many2one(
        "res.users", "Utilisateur", help="Compte utilisateur (espace étudiant)."
    )
    note_ids = fields.One2many("ensiasd.note", "etudiant_id", "Notes")
    active = fields.Boolean(default=True, tracking=True)
    display_name_complet = fields.Char(compute="_compute_nom_complet", store=True)

    _check_matricule_uniq = models.Constraint(
        "UNIQUE(matricule)", "RG-01 : le matricule étudiant doit être unique."
    )

    @api.depends("nom", "prenom", "matricule")
    def _compute_nom_complet(self):
        for rec in self:
            rec.display_name_complet = f"{rec.nom} {rec.prenom}"

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.matricule} — {rec.nom} {rec.prenom}"

    @api.constrains("email")
    def _check_email(self):
        for rec in self:
            if rec.email and not re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+", rec.email):
                raise ValidationError(_("Adresse email invalide : %s") % rec.email)

    @api.constrains("date_naissance")
    def _check_date_naissance(self):
        for rec in self:
            if rec.date_naissance and rec.date_naissance >= fields.Date.context_today(rec):
                raise ValidationError(_("La date de naissance doit être dans le passé."))

    @api.model_create_multi
    def create(self, vals_list):
        etudiants = super().create(vals_list)
        for rec in etudiants:
            if not rec.partner_id:
                partner = self.env["res.partner"].create(
                    {
                        "name": f"{rec.nom} {rec.prenom}",
                        "email": rec.email or False,
                        "phone": rec.telephone or False,
                        "comment": f"Étudiant {rec.matricule} ({rec.filiere_id.code}).",
                    }
                )
                rec.partner_id = partner
        return etudiants

    def action_creer_utilisateur(self):
        """Crée le compte utilisateur (profil Étudiant) du record ; usage admin."""
        group_etudiant = self.env.ref("ensiasd_school.group_ensiasd_etudiant")
        portal_group = self.env.ref("base.group_user")
        for rec in self:
            if rec.user_id:
                continue
            login = rec.email or f"{rec.matricule.lower()}@etu.ensiasd.ac.ma"
            user = self.env["res.users"].create(
                {
                    "name": f"{rec.nom} {rec.prenom}",
                    "login": login,
                    "email": rec.email or login,
                    "group_ids": [(6, 0, [portal_group.id, group_etudiant.id])],
                    "lang": "fr_FR",
                }
            )
            rec.user_id = user
        return True
