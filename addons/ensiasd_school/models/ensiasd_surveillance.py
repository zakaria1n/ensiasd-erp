# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdSurveillance(models.Model):
    """Surveillance d'une évaluation par un professeur (affectation dédiée)."""

    _name = "ensiasd.surveillance"
    _description = "Surveillance"
    _order = "date_eval, heure_debut"

    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur surveillant", required=True, ondelete="cascade"
    )
    eval_type = fields.Selection(
        [("controle", "Contrôle"), ("examen", "Examen")],
        "Type d'évaluation", required=True,
    )
    controle_id = fields.Many2one("ensiasd.controle", "Contrôle", ondelete="cascade")
    examen_id = fields.Many2one("ensiasd.examen", "Examen", ondelete="cascade")
    name = fields.Char("Référence", compute="_compute_ref", store=True)
    module_id = fields.Many2one("ensiasd.module", "Module", compute="_compute_horaires", store=True)
    date_eval = fields.Date("Date", compute="_compute_horaires", store=True)
    heure_debut = fields.Float(compute="_compute_horaires", store=True)
    heure_fin = fields.Float(compute="_compute_horaires", store=True)
    salle = fields.Char(compute="_compute_horaires", store=True)
    annee_id = fields.Many2one(
        "ensiasd.annee",
        "Année universitaire",
        required=True,
        default=lambda self: self.env["ensiasd.annee"].search([("est_courante", "=", True)], limit=1),
    )

    def _get_eval_record(self):
        self.ensure_one()
        return self.controle_id or self.examen_id

    @api.depends("controle_id", "examen_id")
    def _compute_ref(self):
        for rec in self:
            ev = rec._get_eval_record()
            rec.name = ev.name if ev else ""

    @api.depends("controle_id", "examen_id")
    def _compute_horaires(self):
        for rec in self:
            ev = rec._get_eval_record()
            if ev:
                rec.module_id = ev.module_id
                rec.date_eval = ev.date_eval
                rec.heure_debut = ev.heure_debut
                rec.heure_fin = ev.heure_fin
                rec.salle = ev.salle
            else:
                rec.module_id = False
                rec.date_eval = False
                rec.heure_debut = 0.0
                rec.heure_fin = 0.0
                rec.salle = False

    @api.constrains("professeur_id", "date_eval", "heure_debut", "heure_fin")
    def _check_surveillance_unique(self):
        """RG-10 : un professeur ne peut pas surveiller deux évaluations simultanées."""
        for rec in self:
            ev = rec._get_eval_record()
            if not ev or not ev.date_eval:
                continue
            domain = [
                ("id", "!=", rec.id),
                ("professeur_id", "=", rec.professeur_id.id),
                ("date_eval", "=", ev.date_eval),
            ]
            for other in self.env["ensiasd.surveillance"].search(domain):
                if other.heure_debut < ev.heure_fin and ev.heure_debut < other.heure_fin:
                    raise ValidationError(
                        _("RG-10 : %s ne peut pas surveiller %s et %s le %s (créneaux qui se chevauchent).")
                        % (rec.professeur_id.display_name,
                           other.name or (other._get_eval_record().name if other._get_eval_record() else ""),
                           ev.name, ev.date_eval)
                    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._check_surveillance_unique()
        return records

    def write(self, vals):
        res = super().write(vals)
        self._check_surveillance_unique()
        return res
