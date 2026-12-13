# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdModule(models.Model):
    """Module scolaire enseigné dans une filière."""

    _name = "ensiasd.module"
    _description = "Module scolaire"
    _order = "code"

    name = fields.Char("Intitulé du module", required=True)
    code = fields.Char("Code", required=True)
    filiere_id = fields.Many2one("ensiasd.filiere", "Filière", required=True, ondelete="restrict")
    coefficient = fields.Integer("Coefficient", default=1)
    volume_horaire = fields.Integer("Volume horaire (h)", default=24)
    professeur_ids = fields.Many2many(
        "ensiasd.professeur",
        "ensiasd_module_prof_rel",
        "module_id",
        "professeur_id",
        string="Professeurs affectés",
    )
    responsable_id = fields.Many2one(
        "ensiasd.professeur",
        "Professeur responsable",
        compute="_compute_responsable",
        store=True,
        readonly=False,
    )
    seance_ids = fields.One2many("ensiasd.seance", "module_id", "Séances")
    controle_ids = fields.One2many("ensiasd.controle", "module_id", "Contrôles")
    examen_ids = fields.One2many("ensiasd.examen", "module_id", "Examens")
    support_ids = fields.One2many("ensiasd.support", "module_id", "Supports pédagogiques")
    nb_etudiants = fields.Integer(compute="_compute_effectif")
    active = fields.Boolean(default=True)

    _check_code_uniq = models.Constraint(
        "UNIQUE(code)", "Le code de module doit être unique."
    )
    _check_coef_pos = models.Constraint(
        "CHECK(coefficient > 0)", "Le coefficient doit être strictement positif."
    )

    @api.depends("professeur_ids")
    def _compute_responsable(self):
        for rec in self:
            rec.responsable_id = rec.professeur_ids[:1]

    def _compute_effectif(self):
        for rec in self:
            rec.nb_etudiants = len(
                rec.filiere_id.etudiant_ids.filtered(lambda e: e.active)
            )
