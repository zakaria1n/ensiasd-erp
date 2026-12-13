# -*- coding: utf-8 -*-
from datetime import datetime, timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdEvaluationMixin(models.AbstractModel):
    """Champs, contraintes et comportements communs aux contrôles et examens."""

    _name = "ensiasd.evaluation.mixin"
    _description = "Mixin évaluation"

    name = fields.Char("Référence", required=True, index=True)
    module_id = fields.Many2one("ensiasd.module", "Module", required=True, ondelete="cascade")
    filiere_id = fields.Many2one(
        "ensiasd.filiere", "Filière", ondelete="cascade",
        compute="_compute_filiere", store=True, readonly=False,
    )
    date_eval = fields.Date("Date", required=True)
    heure_debut = fields.Float("Heure de début", required=True, default=8.5)
    duree_heures = fields.Float("Durée (h)", required=True, default=1.5)
    heure_fin = fields.Float(compute="_compute_heure_fin", store=True)
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur responsable", ondelete="restrict",
        compute="_compute_prof", store=True, readonly=False,
    )
    salle = fields.Char("Salle", required=True, default="Amphi A")
    annee_id = fields.Many2one(
        "ensiasd.annee",
        "Année universitaire",
        required=True,
        default=lambda self: self.env["ensiasd.annee"].search([("est_courante", "=", True)], limit=1),
    )
    calendrier_start = fields.Datetime(compute="_compute_calendrier", store=True)
    calendrier_stop = fields.Datetime(compute="_compute_calendrier", store=True)
    event_id = fields.Many2one(
        "calendar.event", "Événement d'agenda", readonly=True,
        help="Événement Calendrier créé pour le professeur responsable et les surveillants.",
    )

    @api.depends("module_id")
    def _compute_filiere(self):
        for rec in self:
            rec.filiere_id = rec.module_id.filiere_id

    @api.depends("module_id")
    def _compute_prof(self):
        for rec in self:
            rec.professeur_id = rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]

    @api.depends("heure_debut", "duree_heures")
    def _compute_heure_fin(self):
        for rec in self:
            rec.heure_fin = rec.heure_debut + rec.duree_heures

    @api.depends("date_eval", "heure_debut", "duree_heures")
    def _compute_calendrier(self):
        for rec in self:
            base = rec.date_eval or fields.Date.today()
            start = datetime(base.year, base.month, base.day, int(rec.heure_debut),
                             round((rec.heure_debut % 1) * 60))
            rec.calendrier_start = start
            rec.calendrier_stop = start + timedelta(hours=rec.duree_heures)

    @api.constrains("heure_debut", "duree_heures", "date_eval")
    def _check_horaires(self):
        for rec in self:
            if rec.duree_heures <= 0:
                raise ValidationError(_("La durée doit être strictement positive."))
            if rec.heure_fin > 22.0:
                raise ValidationError(_("Une évaluation ne peut pas se terminer après 22h00."))

    def _intervalle(self):
        return self.date_eval, self.heure_debut, self.heure_debut + self.duree_heures

    def _check_conflits_surveillance(self):
        """RG-10 : aucun professeur (responsable ou surveillant) ne peut être
        affecté à deux évaluations qui se chevauchent le même jour."""
        for rec in self:
            d1, h1, f1 = rec._intervalle()
            model_soeur = "ensiasd.controle" if rec._name == "ensiasd.examen" else "ensiasd.examen"
            impliques = rec.surveillant_ids | rec.professeur_id
            soeurs = self.env[model_soeur].search([("date_eval", "=", d1)])
            for other in soeurs:
                h2, f2 = other.heure_debut, other.heure_fin
                if not (h2 < f1 and h1 < f2):
                    continue
                impliques_autres = other.surveillant_ids | other.professeur_id
                communs = impliques & impliques_autres
                if communs:
                    raise ValidationError(
                        _("RG-10 : conflit de surveillance — %s est déjà affecté(e) à %s "
                          "(%s le %s de %sh à %sh).")
                        % (communs[0].display_name, other.name, other.module_id.code,
                           d1, h2, f2)
                    )

    def _sync_surveillances(self):
        """Reflète surveillant_ids dans l'entité dédiée ensiasd.surveillance."""
        Surveillance = self.env["ensiasd.surveillance"]
        for rec in self:
            eval_type = "controle" if rec._name == "ensiasd.controle" else "examen"
            existantes = Surveillance.search(
                [("eval_type", "=", eval_type),
                 ("controle_id", "=", rec.id if eval_type == "controle" else False),
                 ("examen_id", "=", rec.id if eval_type == "examen" else False)]
            )
            attendus = rec.surveillant_ids.ids
            existantes.filtered(lambda s: s.professeur_id.id not in attendus).unlink()
            existants = set(existantes.mapped("professeur_id").ids)
            for prof_id in attendus:
                if prof_id not in existants:
                    Surveillance.create(
                        {
                            "professeur_id": prof_id,
                            "eval_type": eval_type,
                            "controle_id": rec.id if eval_type == "controle" else False,
                            "examen_id": rec.id if eval_type == "examen" else False,
                        }
                    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            rec._check_conflits_surveillance()
            rec._sync_surveillances()
            rec._sync_calendar_event()
        return records

    def write(self, vals):
        res = super().write(vals)
        self._check_conflits_surveillance()
        self._sync_surveillances()
        self._sync_calendar_event()
        return res

    def _sync_calendar_event(self):
        """Synchronise un événement du module standard Calendrier pour chaque évaluation,
        partagé entre le professeur responsable et les surveillants."""
        for rec in self:
            if not rec.date_eval:
                continue
            type_lib = "Contrôle" if rec._name == "ensiasd.controle" else "Examen"
            name = f"{type_lib} {rec.module_id.code} — {rec.filiere_id.code}"
            partners = (rec.professeur_id | rec.surveillant_ids).mapped("partner_id")
            vals = {
                "name": name,
                "start": rec.calendrier_start,
                "stop": rec.calendrier_stop,
                "location": rec.salle,
                "partner_ids": [(6, 0, partners.ids)],
                "privacy": "confidential",
            }
            if rec.event_id:
                rec.event_id.write(vals)
            else:
                event = self.env["calendar.event"].create(vals)
                rec.event_id = event

    def unlink(self):
        events = self.mapped("event_id")
        res = super().unlink()
        events.unlink()
        return res


class EnsiasdControle(models.Model):
    """Contrôle continu, par filière et par module."""

    _name = "ensiasd.controle"
    _description = "Contrôle"
    _inherit = ["ensiasd.evaluation.mixin"]
    _order = "date_eval desc, heure_debut"

    note_ids = fields.One2many("ensiasd.note", "controle_id", "Notes")
    surveillant_ids = fields.Many2many(
        "ensiasd.professeur",
        "ensiasd_controle_surveillant_rel",
        "controle_id",
        "professeur_id",
        string="Surveillants",
    )


class EnsiasdExamen(models.Model):
    """Examen final, par filière et par module."""

    _name = "ensiasd.examen"
    _description = "Examen"
    _inherit = ["ensiasd.evaluation.mixin"]
    _order = "date_eval desc, heure_debut"

    note_ids = fields.One2many("ensiasd.note", "examen_id", "Notes")
    surveillant_ids = fields.Many2many(
        "ensiasd.professeur",
        "ensiasd_examen_surveillant_rel",
        "examen_id",
        "professeur_id",
        string="Surveillants",
    )
