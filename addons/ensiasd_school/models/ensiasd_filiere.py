# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdFiliere(models.Model):
    """Filière de formation (ex : Génie Informatique - 2ème année)."""

    _name = "ensiasd.filiere"
    _description = "Filière"
    _order = "code"

    name = fields.Char("Nom de la filière", required=True)
    code = fields.Char("Code", required=True)
    niveau = fields.Char(
        "Niveau",
        required=True,
        default="2ème année",
    )
    annee_id = fields.Many2one(
        "ensiasd.annee",
        "Année universitaire",
        required=True,
        default=lambda self: self._default_annee(),
    )
    module_ids = fields.One2many("ensiasd.module", "filiere_id", "Modules")
    etudiant_ids = fields.One2many("ensiasd.etudiant", "filiere_id", "Étudiants")
    nb_etudiants = fields.Integer(compute="_compute_effectifs", string="Étudiants")
    nb_modules = fields.Integer(compute="_compute_effectifs", string="Modules")
    moyenne_generale = fields.Float(
        "Moyenne générale",
        compute="_compute_effectifs",
        help="Moyenne des notes finales des étudiants actifs de la filière.",
    )
    active = fields.Boolean(default=True)

    _check_code_uniq = models.Constraint(
        "UNIQUE(code)", "Le code de filière doit être unique."
    )

    @api.model
    def _default_annee(self):
        return self.env["ensiasd.annee"].search([("est_courante", "=", True)], limit=1)

    def _compute_effectifs(self):
        for rec in self:
            etudiants = rec.etudiant_ids.filtered(lambda e: e.active)
            rec.nb_etudiants = len(etudiants)
            rec.nb_modules = len(rec.module_ids)
            notes = self.env["ensiasd.note"].search(
                [("etudiant_id", "in", etudiants.ids), ("type", "=", "finale")]
            )
            rec.moyenne_generale = (
                sum(notes.mapped("valeur")) / len(notes) if notes else 0.0
            )
