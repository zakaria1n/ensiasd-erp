# -*- coding: utf-8 -*-
"""Surveillance d'une évaluation par un professeur (affectation dédiée).

Entité miroir des surveillants d'évaluation, alimentée automatiquement. Le
contrôle RG-10 y est défendu en profondeur : un professeur ne peut pas
surveiller une évaluation pendant qu'il enseigne, ni surveiller deux
évaluations simultanées.
"""
from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .ensiasd_rules import erreur, creneau


class EnsiasdSurveillance(models.Model):
    _name = "ensiasd.surveillance"
    _description = "Surveillance"
    _order = "date_activite, heure_debut"

    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur surveillant", required=True, ondelete="cascade", index=True)
    controle_id = fields.Many2one("ensiasd.controle", "Contrôle", ondelete="cascade", index=True)
    examen_id = fields.Many2one("ensiasd.examen", "Examen", ondelete="cascade", index=True)
    name = fields.Char(compute="_compute_horaires", store=True)
    module_id = fields.Many2one("ensiasd.module", "Module", compute="_compute_horaires", store=True)
    date_activite = fields.Date("Date", compute="_compute_horaires", store=True)
    heure_debut = fields.Float(compute="_compute_horaires", store=True)
    heure_fin = fields.Float(compute="_compute_horaires", store=True)
    salle = fields.Char(compute="_compute_horaires", store=True)
    annee_id = fields.Many2one(
        "ensiasd.annee", "Année universitaire", required=True,
        default=lambda self: self.env["ensiasd.annee"]._courante(),
    )

    def _get_eval_record(self):
        self.ensure_one()
        return self.controle_id or self.examen_id

    @api.depends("controle_id.date_activite", "controle_id.heure_debut", "controle_id.heure_fin",
                 "controle_id.module_id", "controle_id.salle", "controle_id.state",
                 "examen_id.date_activite", "examen_id.heure_debut", "examen_id.heure_fin",
                 "examen_id.module_id", "examen_id.salle", "examen_id.state")
    def _compute_horaires(self):
        for rec in self:
            ev = rec._get_eval_record()
            if ev and ev.state == "planifie":
                rec.name = "Surveillance %s" % ev.name
                rec.module_id = ev.module_id
                rec.date_activite = ev.date_activite
                rec.heure_debut = ev.heure_debut
                rec.heure_fin = ev.heure_fin
                rec.salle = ev.salle
            else:
                rec.name = ""
                rec.module_id = False
                rec.date_activite = False
                rec.heure_debut = 0.0
                rec.heure_fin = 0.0
                rec.salle = False

    @api.constrains("professeur_id", "controle_id", "examen_id")
    def _check_prof_libre(self):
        """RG-10 en défense supplémentaire : pas de surveillance pendant un cours
        du même professeur, ni sur deux évaluations simultanées."""
        for rec in self:
            ev = rec._get_eval_record()
            if not ev or ev.state != "planifie":
                continue
            date = ev.date_activite
            cible = creneau(ev.calendrier_start, ev.calendrier_stop)
            for seance in self.env["ensiasd.seance"].search([
                ("professeur_id", "=", rec.professeur_id.id),
                ("date_activite", "=", date), ("active", "=", True),
            ]):
                if seance.heure_debut < ev.heure_fin and ev.heure_debut < seance.heure_fin:
                    raise ValidationError(erreur(
                        "RG-10", prof=rec.professeur_id.display_name,
                        autre=seance.name, creneau=cible))
            for other in self.env["ensiasd.surveillance"].search([
                ("id", "!=", rec.id), ("professeur_id", "=", rec.professeur_id.id),
                ("date_activite", "=", date),
            ]):
                if (other.heure_debut or 0.0) < (ev.heure_fin or 0.0) \
                        and (ev.heure_debut or 0.0) < (other.heure_fin or 0.0):
                    raise ValidationError(erreur(
                        "RG-10", prof=rec.professeur_id.display_name,
                        autre=other.name, creneau=cible))
