# -*- coding: utf-8 -*-
import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdProfesseur(models.Model):
    """Professeur, relié à un employé (module hr), un contact et un utilisateur."""

    _name = "ensiasd.professeur"
    _description = "Professeur"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "matricule"

    nom = fields.Char("Nom", required=True, tracking=True)
    prenom = fields.Char("Prénom", required=True, tracking=True)
    matricule = fields.Char("Matricule", required=True, tracking=True, index=True)
    email = fields.Char("Email")
    telephone = fields.Char("Téléphone")
    grade = fields.Selection(
        [
            ("pes", "PES"),
            ("ph", "PH"),
            ("pa", "PA"),
            ("vacataire", "Vacataire"),
        ],
        "Grade",
        default="vacataire",
    )
    module_ids = fields.Many2many(
        "ensiasd.module",
        "ensiasd_module_prof_rel",
        "professeur_id",
        "module_id",
        string="Modules enseignés",
    )
    employee_id = fields.Many2one(
        "hr.employee", "Employé", help="Fiche employé standard Odoo associée au professeur."
    )
    partner_id = fields.Many2one("res.partner", "Contact")
    user_id = fields.Many2one(
        "res.users", "Utilisateur", help="Compte utilisateur (espace professeur)."
    )
    active = fields.Boolean(default=True, tracking=True)

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.matricule} — {rec.nom} {rec.prenom}"

    _check_matricule_uniq = models.Constraint(
        "UNIQUE(matricule)", "RG-02 : l'identifiant professeur doit être unique."
    )

    @api.constrains("email")
    def _check_email(self):
        for rec in self:
            if rec.email and not re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+", rec.email):
                raise ValidationError(_("Adresse email invalide : %s") % rec.email)

    @api.model_create_multi
    def create(self, vals_list):
        profs = super().create(vals_list)
        group_ref = None
        for rec in profs:
            partner = self.env["res.partner"].create(
                {
                    "name": f"{rec.nom} {rec.prenom}",
                    "email": rec.email or False,
                    "phone": rec.telephone or False,
                    "comment": f"Professeur {rec.matricule}.",
                }
            )
            rec.partner_id = partner
            employee = self.env["hr.employee"].create(
                {
                    "name": f"{rec.nom} {rec.prenom}",
                    "work_email": rec.email or False,
                    "work_phone": rec.telephone or False,
                    "department_id": False,
                    "job_title": f"Professeur ({dict(rec._fields['grade'].selection).get(rec.grade, '')})",
                }
            )
            rec.employee_id = employee
        return profs

    def action_creer_utilisateur(self):
        """Crée le compte utilisateur (profil Professeur) du record ; usage admin."""
        group_prof = self.env.ref("ensiasd_school.group_ensiasd_professeur")
        internal = self.env.ref("base.group_user")
        for rec in self:
            if rec.user_id:
                continue
            login = rec.email or f"{rec.matricule.lower()}@ensiasd.ac.ma"
            user = self.env["res.users"].create(
                {
                    "name": f"{rec.nom} {rec.prenom}",
                    "login": login,
                    "email": rec.email or login,
                    "group_ids": [(6, 0, [internal.id, group_prof.id])],
                    "lang": "fr_FR",
                }
            )
            rec.user_id = user
        return True
