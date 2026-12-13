# -*- coding: utf-8 -*-
"""Séance d'enseignement : un créneau réel et daté (pas une ligne hebdomadaire).

Chaque séance porte sa propre date (RG-17) et est contrôlée par le moteur
unifié des conflits (RG-09/10/16/20) à la création comme à la modification.
"""
from odoo import api, fields, models

from .ensiasd_activite import EnsiasdActiviteMixin

TYPES = [("cours", "Cours"), ("td", "TD"), ("tp", "TP")]


class EnsiasdSeance(models.Model):
    _name = "ensiasd.seance"
    _description = "Séance d'enseignement"
    _inherit = ["ensiasd.activite.mixin"]
    _order = "date_activite, heure_debut"

    date_activite = fields.Date("Date de la séance", required=True, index=True)
    heure_fin = fields.Float("Heure de fin", required=True, default=10.5)
    type_seance = fields.Selection(TYPES, "Type", required=True, default="cours")
    salle = fields.Char("Salle", required=True, index=True)
    active = fields.Boolean(default=True, index=True)

    @api.depends("date_activite", "heure_debut", "heure_fin", "module_id", "salle", "type_seance")
    def _compute_name(self):
        for rec in self:
            rec.name = "%s — %s" % (
                dict(TYPES).get(rec.type_seance, ""), rec._libelle_activite())
