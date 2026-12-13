# -*- coding: utf-8 -*-
from odoo import fields, models


class EnsiasdAnnee(models.Model):
    """Année universitaire (ex : 2026-2027)."""

    _name = "ensiasd.annee"
    _description = "Année universitaire"
    _order = "name desc"

    name = fields.Char("Année universitaire", required=True)
    est_courante = fields.Boolean("Année courante", default=False)
    active = fields.Boolean(default=True)

    _check_name_uniq = models.Constraint(
        "UNIQUE(name)", "Le libellé de l'année universitaire doit être unique."
    )
