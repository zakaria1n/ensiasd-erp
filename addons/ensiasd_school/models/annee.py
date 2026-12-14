# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdAnnee(models.Model):
    """Année universitaire (ex. : 2026-2027) et sa période académique."""

    _name = "ensiasd.annee"
    _description = "Année universitaire"
    _order = "date_debut desc, id desc"

    name = fields.Char("Année universitaire", required=True)
    date_debut = fields.Date("Début de la période académique")
    date_fin = fields.Date("Fin de la période académique")
    est_courante = fields.Boolean("Année courante", default=False)
    active = fields.Boolean(default=True)

    _check_name_uniq = models.Constraint(
        "UNIQUE(name)", "Le libellé de l'année universitaire doit être unique."
    )
    _check_periode = models.Constraint(
        "CHECK (date_debut IS NULL OR date_fin IS NULL OR date_fin >= date_debut)",
        "La fin de la période académique doit être postérieure ou égale à son début.",
    )

    @api.model
    def _courante(self):
        """Année marquée courante, sinon la plus récente."""
        annee = self.search([("est_courante", "=", True)], limit=1)
        return annee or self.search([], limit=1)

    def _libelle_periode(self):
        self.ensure_one()
        if self.date_debut and self.date_fin:
            return "%s – %s" % (
                fields.Date.to_string(self.date_debut), fields.Date.to_string(self.date_fin))
        return "période non définie"

    def _date_dans_periode(self, date_locale):
        """True si la date locale appartient à la période académique (RG-17)."""
        self.ensure_one()
        if not self.date_debut or not self.date_fin or not date_locale:
            return True
        return self.date_debut <= date_locale <= self.date_fin
